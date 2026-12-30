"""Tests of get_catalog.py against a small stand-in for OBIEE's web service."""
import contextlib
import csv
import http.server
import io
import os
import shutil
import sys
import tempfile
import threading
import unittest
import xml.etree.ElementTree as ET
from unittest import mock
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import get_catalog  # noqa: E402

NS = "urn://test.example/v7"
REPORT = '<?xml version="1.0" encoding="utf-16"?><saw:report xmlns:saw="com.siebel.analytics.web/report/v1.1">é</saw:report>'
TREE = {
    "/shared": [("/shared/01. Sales", "Folder"), ("/shared/Components", "Folder"), ("/shared/Locked", "Folder"),
                ("/shared/Shortcut", "Link")],
    "/shared/01. Sales": [("/shared/01. Sales/Profit \\/ Loss & Tax", "Object"),
                          ("/shared/01. Sales/logo.gif", "Object"), ("/shared/01. Sales/Secret", "Object")],
    "/shared/Components": [("/shared/Components/R%d" % i, "Object") for i in range(45)],
}
WSDL = """<definitions xmlns="http://schemas.xmlsoap.org/wsdl/" xmlns:soap="http://schemas.xmlsoap.org/wsdl/soap/"
 targetNamespace="%s"><service name="S">
 <port name="WebCatalogServiceSoap"><soap:address location="http://internal:1/x/saw.dll?SoapImpl=webCatalogService"/></port>
 <port name="SAWSessionServiceSoap"><soap:address location="http://internal:1/x/saw.dll?SoapImpl=nQSessionService"/></port>
</service></definitions>""" % NS


class Handler(http.server.BaseHTTPRequestHandler):
    sso = False
    calls = []

    def log_message(self, *args):
        pass

    def reply(self, body, code=200):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.sso:
            self.send_response(302)
            self.send_header("Location", "http://sso.example/login")
            self.end_headers()
        else:
            self.reply(WSDL if self.path == "/analytics-ws/saw.dll/wsdl/v7" else "no", 200)

    def do_POST(self):
        request = ET.fromstring(self.rfile.read(int(self.headers["Content-Length"])))[0][0]
        name = request.tag.replace("{%s}" % NS, "")
        values = {}
        for e in request:
            values.setdefault(e.tag.replace("{%s}" % NS, ""), []).append(e.text)
        Handler.calls.append((name, self.path))
        if name == "logon":
            if values["password"] != ["p<&w"]:
                return self.fault("Invalid credentials")
            return self.result(name, "<sessionID>s1</sessionID>")
        assert values["sessionID"] == ["s1"]
        if name == "logoff":
            return self.result(name, "")
        if name == "getSubItems":
            path = values["path"][0]
            if path not in TREE:
                return self.fault("Access denied")
            return self.result(name, "".join(
                "<itemInfo><path>%s</path><type>%s</type></itemInfo>" % (escape(p), t) for p, t in TREE[path]))
        out = ""
        for path in values["paths"]:
            body = "" if path.endswith((".gif", "Secret")) else "<catalogObject>%s</catalogObject>" % escape(REPORT)
            error = "<errorInfo><message>No permission</message></errorInfo>" if path.endswith("Secret") else ""
            out += "<catalogObject>%s<itemInfo><path>%s</path></itemInfo>%s</catalogObject>" % (body, escape(path), error)
        return self.result(name, out)

    def envelope(self, body, code=200):
        self.reply('<e:Envelope xmlns:e="%s"><e:Body>%s</e:Body></e:Envelope>' % (get_catalog.SOAP, body), code)

    def result(self, name, body):
        self.envelope('<%sResult xmlns="%s">%s</%sResult>' % (name, NS, body, name))

    def fault(self, message):
        self.envelope("<e:Fault><faultstring>%s</faultstring></e:Fault>" % message, 500)


class GetCatalogTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)
        self.out = os.path.join(self.folder, "catalog")
        Handler.sso, Handler.calls = False, []
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def run_it(self, *more, password="p<&w"):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("getpass.getpass", return_value=password), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            code = get_catalog.main(["--url", "http://127.0.0.1:%d" % self.server.server_port, "--user", "u",
                                     "--out", self.out] + list(more))
        return code, out.getvalue(), err.getvalue()

    def test_tree_is_the_inside_of_shared(self):
        code, out, _ = self.run_it()
        self.assertEqual(3, code)
        self.assertIn("46 objects saved", out)
        self.assertEqual(["01%2e+Sales", "Co%6dponents"], sorted(os.listdir(self.out)))
        with open(os.path.join(self.out, "01%2e+Sales", "Profit+%2f+Loss+%26+Tax"), "rb") as handle:
            data = handle.read()
        self.assertEqual("é", ET.fromstring(data).text)
        with open(self.out + "-problems.csv", encoding="utf-8-sig", newline="") as handle:
            problems = dict(list(csv.reader(handle))[1:])
        self.assertEqual({"/shared/Locked", "/shared/Shortcut", "/shared/01. Sales/logo.gif",
                          "/shared/01. Sales/Secret"}, set(problems))
        self.assertIn("No permission", problems["/shared/01. Sales/Secret"])
        self.assertEqual({"logon", "getSubItems", "readObjects", "logoff"}, {c[0] for c in Handler.calls})

    def test_part_of_shared_keeps_its_place(self):
        self.assertEqual(0, self.run_it("--path", "/shared/Components")[0])
        self.assertEqual(45, len(os.listdir(os.path.join(self.out, "Co%6dponents"))))

    def test_wrong_password_and_single_sign_on_say_so(self):
        code, _, err = self.run_it(password="no")
        self.assertEqual((2, True), (code, "Invalid credentials" in err))
        Handler.sso = True
        code, _, err = self.run_it()
        self.assertEqual((2, True), (code, "single sign-on" in err))

    def test_refuses_a_folder_with_content(self):
        os.makedirs(os.path.join(self.out, "old"))
        with self.assertRaises(SystemExit):
            self.run_it()


if __name__ == "__main__":
    unittest.main()
