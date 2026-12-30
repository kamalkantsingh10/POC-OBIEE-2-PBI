#!/usr/bin/env python3
"""Download the OBIEE Web Catalog as a folder tree, through OBIEE's own web service.

    python tools\\get_catalog.py --url http://host:port --user NAME --out knowledge\\input\\catalog

Needs a BI login, and no access to the server's files. It only reads: the calls are logon, getSubItems,
readObjects and logoff. Python 3.8 and the standard library are enough, and this file runs on its own.

The output folder holds what is inside /shared, not a folder named "shared": that is where the extractor
expects the tree to begin. What could not be read is listed in <out>-problems.csv.

Exit codes: 0 everything was read; 2 wrong usage, or it could not start; 3 done, with problems listed.
"""
import argparse
import csv
import getpass
import http.cookiejar
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
PLACEHOLDER = "PUT-THE-EXPORT-HERE.md"
BATCH = 20
# Arguments in Oracle's documented order; the order in the server's WSDL wins when it gives one.
ORDER = {
    "logon": ["name", "password"],
    "logoff": ["sessionID"],
    "getSubItems": ["path", "mask", "resolveLinks", "options", "sessionID"],
    "readObjects": ["paths", "resolveLinks", "errorMode", "returnOptions", "sessionID"],
}


class ServiceError(Exception):
    """The server could not be reached, or answered with something that is not a result."""


class Fault(ServiceError):
    """The server understood the call and refused it."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect means a single sign-on page; following it would lose the call or send it elsewhere."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def local(element):
    return element.tag.rsplit("}", 1)[-1]


def child(element, name):
    return next((c for c in element if local(c) == name), None)


def text(element, name):
    found = None if element is None else child(element, name)
    return "" if found is None else (found.text or "")


class Client:
    def __init__(self, base, version, timeout, context=None):
        self.timeout = timeout
        handlers = [NoRedirect(), urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())]
        if context is not None:
            handlers.append(urllib.request.HTTPSHandler(context=context))
        self.opener = urllib.request.build_opener(*handlers)
        self.base = base
        self.session = ""
        self.read_wsdl("%s/wsdl/%s" % (base, version))

    def send(self, url, data=None, headers=None):
        request = urllib.request.Request(url, data=data, headers=headers or {})
        try:
            with self.opener.open(request, timeout=self.timeout) as reply:
                return reply.read()
        except urllib.error.HTTPError as e:
            body = e.read()
            if e.code == 500 and b"Fault" in body:
                return body
            if 300 <= e.code < 400:
                raise ServiceError("%s sends the call to another page (%s). That is usually single sign-on: "
                                   "ask for an address of the web service that is not behind it."
                                   % (url, e.headers.get("Location", "?").split("?")[0]))
            raise ServiceError("%s answered HTTP %d %s" % (url, e.code, e.reason))
        except (OSError, urllib.error.URLError) as e:
            raise ServiceError("cannot reach %s: %s" % (url, getattr(e, "reason", e)))

    @staticmethod
    def parse(body, what):
        try:
            return ET.fromstring(body)
        except ET.ParseError as e:
            start = body[:80].decode("utf-8", "replace").replace("\n", " ")
            raise ServiceError("%s is not XML (%s). It starts: %s" % (what, e, start))

    def read_wsdl(self, url):
        root = self.parse(self.send(url), url)
        self.namespace = root.get("targetNamespace")
        if local(root) != "definitions" or not self.namespace:
            raise ServiceError("%s is not a web service description (WSDL)" % url)
        self.arguments, self.actions, self.endpoints = dict(ORDER), {}, {}
        for schema in (e for e in root.iter() if local(e) == "schema"):
            for element in schema:
                if local(element) == "element" and element.get("name") in ORDER:
                    names = [e.get("name") for e in element.iter()
                             if local(e) == "element" and e is not element and e.get("name")]
                    if names:
                        self.arguments[element.get("name")] = names
                        self.namespace = schema.get("targetNamespace") or self.namespace
        for binding in (e for e in root if local(e) == "binding"):
            for operation in (e for e in binding if local(e) == "operation"):
                inner = child(operation, "operation")
                if inner is not None:
                    self.actions[operation.get("name")] = inner.get("soapAction", "")
        for port in (e for e in root.iter() if local(e) == "port"):
            address = child(port, "address")
            if address is not None:
                # Only the query is used: the WSDL often names the server by an address of its own.
                query = urllib.parse.urlsplit(address.get("location", "")).query
                self.endpoints[port.get("name", "").lower()] = query

    def endpoint(self, service, default):
        for name, query in self.endpoints.items():
            if service.lower() in name and "soapimpl" in query.lower():
                return "%s?%s" % (self.base, query)
        return "%s?SoapImpl=%s" % (self.base, default)

    def call(self, operation, **values):
        if operation in ("logon", "logoff"):
            url = self.endpoint("SAWSessionService", "nQSessionService")
        else:
            url = self.endpoint("WebCatalogService", "webCatalogService")
        if operation != "logon":
            values["sessionID"] = self.session
        parts = []
        for name in self.arguments[operation]:
            value = values.get(name)
            for one in value if isinstance(value, list) else [] if value is None else [value]:
                parts.append("<w:%s>%s</w:%s>" % (name, escape(str(one)), name))
        envelope = ('<?xml version="1.0" encoding="UTF-8"?><s:Envelope xmlns:s="%s" xmlns:w="%s"><s:Body>'
                    "<w:%s>%s</w:%s></s:Body></s:Envelope>"
                    % (SOAP, escape(self.namespace, {'"': "&quot;"}), operation, "".join(parts), operation))
        root = self.parse(self.send(url, envelope.encode("utf-8"), {
            "Content-Type": "text/xml; charset=utf-8",
            "SOAPAction": '"%s"' % self.actions.get(operation, "")}), "the answer to " + operation)
        body = child(root, "Body")
        if body is None or not len(body):
            raise ServiceError("the answer to %s is not a SOAP message" % operation)
        if local(body[0]) == "Fault":
            fault = body[0]
            detail = " ".join(" ".join(fault.itertext()).split())
            raise Fault((text(fault, "faultstring") or detail)[:500])
        return body[0]

    def logon(self, user, password):
        result = self.call("logon", name=user, password=password)
        self.session = next((e.text or "" for e in result.iter() if local(e) == "sessionID"), "")
        if not self.session:
            raise ServiceError("logon gave no session")

    def children(self, path):
        result = self.call("getSubItems", path=path, mask="*", resolveLinks="false")
        return [(text(e, "path"), text(e, "type")) for e in result if local(e) == "itemInfo"]

    def objects(self, paths):
        """(path, xml, problem) for each path asked for."""
        result = self.call("readObjects", paths=paths, resolveLinks="false", errorMode="FullDetails",
                           returnOptions="ObjectAsString")
        found = [e for e in result if local(e) == "catalogObject"]
        if len(found) != len(paths):
            raise ServiceError("asked for %d objects, got %d" % (len(paths), len(found)))
        answer = []
        for asked, item in zip(paths, found):
            given = text(child(item, "itemInfo"), "path")
            if given and given.lower() != asked.lower():
                raise ServiceError("asked for %s, got %s" % (asked, given))
            error = child(item, "errorInfo")
            problem = "" if error is None else " ".join(" ".join(error.itertext()).split())
            answer.append((asked, text(item, "catalogObject"), problem))
        return answer


def segment(name):
    """A catalog name as OBIEE writes it on disk: space is +, anything unusual is %xx in UTF-8."""
    out = "".join(chr(b) if re.match(rb"[A-Za-z0-9_()\-]", bytes([b])) else "+" if b == 0x20 else "%%%02x" % b
                  for b in name.encode("utf-8"))
    # Windows reserves names such as con and com1; OBIEE escapes the third letter, as in co%6dponents.
    if re.match(r"(con|com|prn|aux|nul|lpt)", out, re.I):
        out = out[:2] + "%%%02x" % ord(out[2]) + out[3:]
    return out


def split(path):
    r"""The names in a catalog path. A slash inside a name is written \/ by OBIEE."""
    return [p.replace("\\/", "/") for p in re.split(r"(?<!\\)/", path) if p]


def save(out, root, path, xml):
    names = split(path)[len(split(root)):]
    if root != "/shared":
        names = split(root)[1:] + names  # a part of /shared keeps its place in the tree
    target = os.path.join(os.path.abspath(out), *[segment(n) for n in names])
    if os.name == "nt" and not target.startswith("\\\\"):
        target = "\\\\?\\" + target  # catalog paths often pass Windows' 260 characters
    os.makedirs(os.path.dirname(target), exist_ok=True)
    # The text is written as UTF-8, so a declaration of another encoding would be false.
    xml = re.sub(r"^(<\?xml[^>]*?)\s+encoding\s*=\s*(\"[^\"]*\"|'[^']*')", r"\1", xml.lstrip("\ufeff \t\r\n"))
    with open(target, "x", encoding="utf-8", newline="") as handle:
        handle.write(xml)


def download(client, root, out, say=print):
    problems, saved, folders = [], 0, 0
    pending, seen = [root], set()
    while pending:
        folder = pending.pop()
        if folder.lower() in seen:
            continue
        seen.add(folder.lower())
        try:
            items = client.children(folder)
        except Fault as e:
            problems.append((folder, "folder not listed: %s" % e))
            continue
        folders += 1
        objects = []
        for path, kind in items:
            if not path.lower().startswith(folder.rstrip("/").lower() + "/"):
                problems.append((path or folder, "unexpected path in the list of %s" % folder))
            elif kind == "Folder":
                pending.append(path)
            elif kind == "Object":
                objects.append(path)
            else:
                problems.append((path, "not read: the catalog lists it as %s" % (kind or "no type")))
        for at in range(0, len(objects), BATCH):
            group = objects[at:at + BATCH]
            try:
                results = client.objects(group)
            except ServiceError:
                # One bad object can spoil the whole answer: ask for each alone to find it.
                results = []
                for path in group:
                    try:
                        results += client.objects([path])
                    except ServiceError as e:
                        results.append((path, "", str(e)))
            for path, xml, problem in results:
                if problem or not xml.strip():
                    problems.append((path, problem or "no text came back (an image or another binary file?)"))
                    continue
                try:
                    save(out, root, path, xml)
                    saved += 1
                except OSError as e:
                    problems.append((path, "could not be written: %s" % e))
        if folders % 25 == 0:
            say("  %d folders, %d objects so far" % (folders, saved))
    return folders, saved, problems


def address(url):
    """The address of saw.dll, from whatever form of it was given."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username:
        raise ValueError("--url must look like http://host:port")
    path = re.sub(r"(saw\.dll).*$", r"\1", parts.path, flags=re.I)
    if not path.lower().endswith("saw.dll"):
        path = "/analytics-ws/saw.dll"
    return "%s://%s%s" % (parts.scheme, parts.netloc, path)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Download the OBIEE Web Catalog as a folder tree (read only).")
    parser.add_argument("--url", required=True, help="http://host:port of OBIEE, or the full address of saw.dll")
    parser.add_argument("--user", required=True, help="your BI user name; the password is asked for")
    parser.add_argument("--out", required=True, help="a new or empty folder")
    parser.add_argument("--path", default="/shared", help='only this folder, for example "/shared/Sales"')
    parser.add_argument("--wsdl", default="v7", help="version of the service description (default v7; try v6)")
    parser.add_argument("--ca-file", help="certificate file (PEM) when https uses your company's own authority")
    parser.add_argument("--timeout", type=int, default=120, help="seconds to wait for one answer (default 120)")
    args = parser.parse_args(argv)
    root = "/" + args.path.strip("/")
    out = os.path.abspath(args.out)
    if (split(root) or [""])[0] != "shared":
        parser.error("--path must be /shared or a folder below it: the extractor reads nothing else")
    try:
        base = address(args.url)
    except ValueError as e:
        parser.error(str(e))
    if os.path.exists(out) and (not os.path.isdir(out) or set(os.listdir(out)) - {PLACEHOLDER}):
        parser.error("%s is not an empty folder; give a new one" % out)

    if base.startswith("http://"):
        print("Note: the address is http, so the password travels unencrypted. Use https if your server has it.")
    try:
        context = ssl.create_default_context(cafile=args.ca_file) if args.ca_file else None
        client = Client(base, args.wsdl, args.timeout, context)
        print("The web service answers. Signing in as %s." % args.user)
        client.logon(args.user, getpass.getpass("Password: "))
    except (ServiceError, OSError) as e:
        print("Could not start: %s" % e, file=sys.stderr)
        return 2

    print("Reading %s ..." % root)
    try:
        folders, saved, problems = download(client, root, out)
    except ServiceError as e:
        print("Stopped, so %s is incomplete: %s" % (out, e), file=sys.stderr)
        return 2
    finally:
        try:
            client.call("logoff")
        except ServiceError:
            pass
    print("%d folders read, %d objects saved in %s" % (folders, saved, out))
    if problems:
        listing = out + "-problems.csv"
        with open(listing, "w", encoding="utf-8-sig", newline="") as handle:
            csv.writer(handle).writerows([("path", "problem")] + problems)
        print("%d not read: see %s" % (len(problems), listing))
    return 3 if problems or not saved else 0


if __name__ == "__main__":
    sys.exit(main())
