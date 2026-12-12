"""Tests of dummy-data. Run: python -m unittest discover -s tools -p "test_kb_dummy.py"

Nothing but Python is needed, and no Knowledge Base: every test writes a specification into a temporary
artifacts folder and reads the files made beside it. The worked example, tools/fixtures/dummy-data/spec.csv,
is the one docs/dummy-data-spec.md points at.
"""
import contextlib
import csv
import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb_dummy  # noqa: E402
import kb_store  # noqa: E402

EXAMPLE = os.path.join(HERE, "fixtures", "dummy-data", "spec.csv")
FIRST = "# Dummy data specification: every value is invented, nothing is real."
HEADER = "table,rows,column,type,role,rule,arguments,empty,source"
# sha256 of the files made from the worked example: a change here means the generator changed what it writes
EXAMPLE_SHA256 = {
    "dummy-dim_date.csv": "38827ea17ad848ea4eea27fa04427916a6cb35612d1268f432672bd26c9684c1",
    "dummy-dim_office.csv": "3fa12e5c1cc60223c5e5604b069aa8c9c6f26c2c840d06a631c2cbee7ccf2a9e",
    "dummy-dim_product.csv": "8045abe51f5eb8eb73e9ce98d3d43680740cf5d802af0326eeb606a52966d092",
    "dummy-fact_sales.csv": "182c98631c9d6492678c4bf5de8f1699607a9633bc1364d3ce817e288c012b19",
}


def run(*argv):
    """The command as tools/kb.py runs it: (exit code, what it printed, what it printed as errors)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = kb_dummy.command_dummy_data(list(argv))
        except kb_store.Stop as stop:
            print("error: %s" % stop, file=sys.stderr)
            code = 2
    return code, out.getvalue(), err.getvalue()


def read(path):
    with open(path, "rb") as handle:
        return handle.read()


class Case(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kbdummy-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.artifacts = os.path.join(self.work, "artifacts")
        self.folder = os.path.join(self.artifacts, "subject-areas", "sales", "code", "dummy-data")
        os.makedirs(self.folder)

    def spec(self, *rows, **how):
        """Writes the specification: the first line, the header (lines 1 and 2), then the rows from line 3."""
        text = "\n".join([how.get("first", FIRST), how.get("header", HEADER)] + list(rows)) + "\n"
        with open(os.path.join(self.folder, "spec.csv"), "wb") as handle:
            handle.write(how.get("mark", b"") + text.replace("\n", how.get("end", "\n")).encode("utf-8"))

    def run_it(self, *more):
        return run("--area", "sales", "--artifacts", self.artifacts, *more)

    def made(self, *rows):
        """Writes the rows as a specification, runs it, and expects it to work."""
        self.spec(*rows)
        code, out, err = self.run_it()
        self.assertEqual((code, err), (0, ""), out + err)
        return out

    def refused(self, *rows, **how):
        """Writes the rows as a specification, runs it, and expects problems: the lines printed as errors."""
        self.spec(*rows, **how)
        code, out, err = self.run_it()
        self.assertEqual((code, out), (2, ""), err)
        self.assertEqual(self.files(), [], "nothing is written when the specification has a problem")
        return err.splitlines()

    def files(self):
        return sorted(name for name in os.listdir(self.folder) if name != "spec.csv")

    def table(self, name):
        """The rows of dummy-<name>.csv as dictionaries."""
        with open(os.path.join(self.folder, "dummy-%s.csv" % name), "r", encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def column(self, table, column):
        return [row[column] for row in self.table(table)]


class ExampleTest(Case):
    """The worked example: a star of a date table, a product table, an office table and a sales fact."""

    def setUp(self):
        Case.setUp(self)
        shutil.copy(EXAMPLE, os.path.join(self.folder, "spec.csv"))
        self.code, self.out, self.err = self.run_it()

    def test_it_is_written_and_reported(self):
        self.assertEqual((self.code, self.err), (0, ""))
        self.assertEqual(self.files(), sorted(EXAMPLE_SHA256))
        lines = self.out.splitlines()
        self.assertIn("dummy-dim_date.csv     366 rows, 5 columns", lines)
        self.assertIn("dummy-fact_sales.csv   5000 rows, 8 columns", lines)
        self.assertIn("tables: 4, with 5606 rows", lines)
        self.assertEqual(lines[-1], "dummy data: invented values, not from OBIEE")

    def test_the_example_says_it_is_invented_and_is_plain_text(self):
        text = read(EXAMPLE)
        self.assertTrue(text.startswith(b"#"))
        self.assertIn(b"invented", text.split(b"\n")[0])
        text.decode("ascii")

    def test_the_bytes_are_the_same_on_every_run(self):
        first = dict((name, read(os.path.join(self.folder, name))) for name in self.files())
        self.assertEqual(dict((name, hashlib.sha256(data).hexdigest()) for name, data in first.items()), EXAMPLE_SHA256)
        self.assertEqual(self.run_it()[0], 0)
        self.assertEqual(dict((name, read(os.path.join(self.folder, name))) for name in self.files()), first)

    def test_the_csv_contract(self):
        data = read(os.path.join(self.folder, "dummy-dim_office.csv"))
        self.assertNotIn(b"\r", data)
        self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
        self.assertTrue(data.endswith(b"\n"))
        lines = data.decode("utf-8").split("\n")
        self.assertEqual(lines[0], '"office_key","office_name","city","state","country","sales_region"')
        self.assertEqual(lines[1], '"OFF-001","Office 01","Highfield","Middle State","Samplonia","North"')
        empty = read(os.path.join(self.folder, "dummy-fact_sales.csv")).split(b"\n")[1]
        self.assertIn(b',"",', empty)

    def test_keys_are_unique_and_references_resolve(self):
        sales = self.table("fact_sales")
        self.assertEqual(len(set(row["sale_id"] for row in sales)), 5000)
        for table, key in (("dim_date", "date_key"), ("dim_product", "product_key"), ("dim_office", "office_key")):
            keys = self.column(table, key)
            self.assertEqual(len(set(keys)), len(keys))
            used = set(row[key] for row in sales)
            self.assertTrue(used <= set(keys))
            self.assertEqual(used, set(keys), "every row of %s has a sale" % table)
        per_office = {}
        for row in sales:
            per_office[row["office_key"]] = per_office.get(row["office_key"], 0) + 1
        self.assertEqual(set(per_office.values()), {125}, "spread=even: the same number of sales for every office")

    def test_hierarchies_roll_up(self):
        offices = self.table("dim_office")
        for child, parent in (("city", "state"), ("state", "country")):
            pairs = set((row[child], row[parent]) for row in offices)
            self.assertEqual(len(pairs), len(set(c for c, _ in pairs)))
            self.assertNotIn("", [p for _, p in pairs])
        self.assertEqual(set((row["city"], row["state"]) for row in offices) & {("Northport", "Upper State")},
                         {("Northport", "Upper State")})
        self.assertEqual(len(set(row["city"] for row in offices)), 6)
        self.assertEqual(set(row["country"] for row in offices), {"Examplia", "Samplonia"})
        self.assertEqual(len(set(self.column("dim_product", "brand"))), 5)
        dates = self.table("dim_date")
        self.assertEqual(dates[59], {"date_key": "2024-02-29", "year": "2024", "quarter": "2024-Q1",
                                     "month": "2024-02", "month_name": "February"})
        self.assertEqual(dates[-1]["date_key"], "2024-12-31")

    def test_measures_the_column_that_may_be_empty_and_the_security_column(self):
        sales = self.table("fact_sales")
        self.assertTrue(all(1 <= int(row["quantity"]) <= 20 for row in sales))
        self.assertTrue(all(1 <= float(row["amount"]) <= 2500 and len(row["amount"].split(".")[1]) == 2 for row in sales))
        self.assertEqual(sum(1 for row in sales if row["promotion_code"] == ""), 3500)
        self.assertEqual(set(row["promotion_code"] for row in sales), {"", "SPRING", "SUMMER", "CLEARANCE"})
        self.assertTrue(all("2024-01-01 08:00:00" <= row["entered_at"] <= "2024-12-31 18:00:00" for row in sales))
        self.assertEqual(set(self.column("dim_office", "sales_region")), {"North", "South", "East"})
        products = self.table("dim_product")
        self.assertEqual(set(row["discontinued"] for row in products), {"true", "false"})
        self.assertGreater(sum(1 for row in products if row["discontinued"] == "false"), 150)


class RuleTest(Case):
    def test_sequence(self):
        self.made("t,4,a,whole number,key,sequence,,,",
                  "t,4,b,whole number,attribute,sequence,start=100; step=10,,",
                  "t,4,c,text,attribute,sequence,start=7; pattern=C-{n:03d}/{n},,",
                  "t,4,d,date,attribute,sequence,start=2024-02-28; step=1,,",
                  "t,4,e,text,attribute,sequence,,,")
        self.assertEqual(self.table("t"), [
            {"a": "1", "b": "100", "c": "C-007/7", "d": "2024-02-28", "e": "1"},
            {"a": "2", "b": "110", "c": "C-008/8", "d": "2024-02-29", "e": "2"},
            {"a": "3", "b": "120", "c": "C-009/9", "d": "2024-03-01", "e": "3"},
            {"a": "4", "b": "130", "c": "C-010/10", "d": "2024-03-02", "e": "4"}])

    def test_one_of_gives_every_value_and_follows_the_weights(self):
        self.made("t,1000,a,text,attribute,one of,values=x|y|z,,",
                  "t,1000,b,text,attribute,one of,values=often|seldom; weights=99|1,,",
                  "t,1000,c,whole number,attribute,one of,values=10|20,,",
                  "t,1000,d,true/false,attribute,one of,values=TRUE|false,,",
                  "t,1000,e,date,attribute,one of,values=2024-01-01|2024-06-30,,")
        rows = self.table("t")
        self.assertEqual(set(row["a"] for row in rows), {"x", "y", "z"})
        counts = [sum(1 for row in rows if row["a"] == v) for v in "xyz"]
        self.assertTrue(all(250 < n < 420 for n in counts), counts)
        seldom = sum(1 for row in rows if row["b"] == "seldom")
        self.assertTrue(1 <= seldom < 40, seldom)
        self.assertEqual(set(row["c"] for row in rows), {"10", "20"})
        self.assertEqual(set(row["d"] for row in rows), {"true", "false"})
        self.assertEqual(set(row["e"] for row in rows), {"2024-01-01", "2024-06-30"})

    def test_one_of_as_a_key_gives_the_values_in_their_order(self):
        self.made("t,3,code,text,key,one of,values=N|S|E,,", "t,3,name,text,attribute,pattern,text=Region {n},,")
        self.assertEqual(self.column("t", "code"), ["N", "S", "E"])
        self.assertEqual(self.column("t", "name"), ["Region 1", "Region 2", "Region 3"])

    def test_whole_number_and_decimal_in_a_range(self):
        self.made("t,500,a,whole number,measure,whole number,min=-3; max=3,,",
                  "t,500,b,number,measure,decimal,min=-1.5; max=1.5; places=1,,",
                  "t,500,c,number,measure,decimal,min=0; max=9; places=0,,",
                  "t,500,d,number,measure,decimal,min=0.001; max=0.002; places=3,,",
                  "t,500,e,number,measure,whole number,min=5; max=5,,",
                  "t,500,f,number,measure,decimal,min=10; max=20,,")
        rows = self.table("t")
        self.assertEqual(set(row["a"] for row in rows), {"-3", "-2", "-1", "0", "1", "2", "3"})
        self.assertEqual(len(set(row["b"] for row in rows)), 31)
        self.assertIn("-0.5", [row["b"] for row in rows])
        self.assertIn("0.0", [row["b"] for row in rows])
        self.assertEqual(set(row["c"] for row in rows), set("0123456789"))
        self.assertEqual(set(row["d"] for row in rows), {"0.001", "0.002"})
        self.assertEqual(set(row["e"] for row in rows), {"5"})
        self.assertTrue(all(len(row["f"]) == 5 and 10 <= float(row["f"]) <= 20 for row in rows))

    def test_date_and_date_and_time_in_a_range(self):
        self.made("t,300,a,date,attribute,date,from=2024-02-27; to=2024-03-02,,",
                  "t,300,b,date and time,attribute,date and time,from=2024-01-01 23:59:58; to=2024-01-02 00:00:01,,",
                  "t,300,c,date and time,attribute,date and time,from=2024-05-01; to=2024-05-01 00:00,,")
        rows = self.table("t")
        self.assertEqual(set(row["a"] for row in rows),
                         {"2024-02-27", "2024-02-28", "2024-02-29", "2024-03-01", "2024-03-02"})
        self.assertEqual(set(row["b"] for row in rows), {"2024-01-01 23:59:58", "2024-01-01 23:59:59",
                                                        "2024-01-02 00:00:00", "2024-01-02 00:00:01"})
        self.assertEqual(set(row["c"] for row in rows), {"2024-05-01 00:00:00"})

    def test_pattern_and_constant(self):
        self.made("t,3,a,text,key,pattern,text=Customer {n:04d},,",
                  "t,3,b,text,attribute,constant,value=EUR,,",
                  "t,3,c,number,attribute,constant,value=1.50,,",
                  "t,3,d,text,attribute,pattern,text=no number,,")
        self.assertEqual(self.table("t")[2], {"a": "Customer 0003", "b": "EUR", "c": "1.50", "d": "no number"})

    def test_determined_by_with_values_given_out_by_the_tool(self):
        self.made("t,400,id,whole number,key,sequence,,,",
                  "t,400,city,text,level,one of,values=c1|c2|c3|c4|c5|c6|c7,,",
                  "t,400,state,text,level,determined by,column=city; values=s1|s2|s3,,",
                  "t,400,country,text,level,determined by,column=state; values=k1|k2,,",
                  "t,400,band,text,level,determined by,column=id; values=low|high,,")
        rows = self.table("t")
        states = dict((row["city"], row["state"]) for row in rows)
        self.assertEqual(len(states), 7)
        self.assertEqual(set((row["city"], row["state"]) for row in rows), set(states.items()))
        self.assertEqual(set(states.values()), {"s1", "s2", "s3"})
        countries = dict((row["state"], row["country"]) for row in rows)
        self.assertEqual(set((row["state"], row["country"]) for row in rows), set(countries.items()))
        self.assertEqual(set(countries.values()), {"k1", "k2"})
        self.assertEqual(sum(1 for row in rows if row["band"] == "low"), 200)

    def test_determined_by_is_empty_where_the_column_it_follows_is_empty(self):
        self.made("t,100,city,text,level,one of,values=a|b,50%,",
                  "t,100,state,text,level,determined by,column=city; map=a>X|b>Y,,")
        self.assertEqual(set((row["city"], row["state"]) for row in self.table("t")), {("a", "X"), ("b", "Y"), ("", "")})

    def test_date_part(self):
        self.made("t,2,d,date,key,sequence,start=2023-12-31,,",
                  "t,2,year,whole number,level,date part,column=d; part=year,,",
                  "t,2,quarter,whole number,level,date part,column=d; part=quarter,,",
                  "t,2,month,whole number,level,date part,column=d; part=month,,",
                  "t,2,day,whole number,attribute,date part,column=d; part=day,,",
                  "t,2,weekday,whole number,attribute,date part,column=d; part=weekday,,",
                  "t,2,mname,text,attribute,date part,column=d; part=month name,,",
                  "t,2,wname,text,attribute,date part,column=d; part=Weekday Name,,",
                  "t,2,ym,text,level,date part,column=d; part=year-month,,",
                  "t,2,yq,text,level,date part,column=d; part=year-quarter,,")
        self.assertEqual(self.table("t"), [
            {"d": "2023-12-31", "year": "2023", "quarter": "4", "month": "12", "day": "31", "weekday": "7",
             "mname": "December", "wname": "Sunday", "ym": "2023-12", "yq": "2023-Q4"},
            {"d": "2024-01-01", "year": "2024", "quarter": "1", "month": "1", "day": "1", "weekday": "1",
             "mname": "January", "wname": "Monday", "ym": "2024-01", "yq": "2024-Q1"}])

    def test_reference_spreads(self):
        self.made("f,1000,even,whole number,reference,reference,to=p.id,,",
                  "f,1000,random,whole number,reference,reference,to=p.id; spread=random,,",
                  "f,1000,skewed,whole number,reference,reference,to=p.id; spread=skewed,,",
                  "p,30,id,whole number,key,sequence,,,",
                  "few,7,p,whole number,reference,reference,to=p.id; spread=even,,")
        rows = self.table("f")
        keys = set(str(n) for n in range(1, 31))
        for name in ("even", "random", "skewed"):
            self.assertEqual(set(row[name] for row in rows), keys, "%s: every parent has a child" % name)
        count = lambda name: sorted(sum(1 for row in rows if row[name] == key) for key in keys)  # noqa: E731
        self.assertEqual(set(count("even")), {33, 34})
        self.assertGreater(count("skewed")[-1], 3 * count("random")[-1])
        few = self.column("few", "p")
        self.assertEqual(len(set(few)), 7)
        self.assertTrue(set(few) <= keys)

    def test_a_table_is_filled_after_the_tables_it_refers_to_whatever_the_order_of_the_specification(self):
        out = self.made("c,5,b,text,reference,reference,to=b.id,,",
                        "b,3,id,text,key,pattern,text=B{n},,",
                        "b,3,a,whole number,reference,reference,to=a.id,,",
                        "a,2,id,whole number,key,sequence,,,")
        self.assertEqual([line.split()[0] for line in out.splitlines()[1:4]],
                         ["dummy-c.csv", "dummy-b.csv", "dummy-a.csv"])
        self.assertTrue(set(self.column("c", "b")) <= {"B1", "B2", "B3"})
        self.assertEqual(set(self.column("b", "a")), {"1", "2"})

    def test_two_references_to_one_table(self):
        self.made("d,10,id,date,key,sequence,start=2024-01-01,,",
                  "f,50,ordered,date,reference,reference,to=d.id,,",
                  "f,50,shipped,date,reference,reference,to=d.id; spread=random,20%,")
        rows = self.table("f")
        days = set(self.column("d", "id"))
        self.assertEqual(set(row["ordered"] for row in rows), days)
        self.assertEqual(sum(1 for row in rows if row["shipped"] == ""), 10)
        self.assertTrue(set(row["shipped"] for row in rows) <= days | {""})
        self.assertNotEqual([row["ordered"] for row in rows], [row["shipped"] for row in rows])

    def test_empty_in_a_share_of_rows(self):
        self.made("t,200,a,text,attribute,pattern,text=v{n},25%,",
                  "t,200,b,whole number,measure,whole number,min=1; max=9,1%,",
                  "t,200,c,text,attribute,constant,value=x,99%,",
                  "one,1,a,text,attribute,constant,value=x,50%,")
        rows = self.table("t")
        self.assertEqual(sum(1 for row in rows if row["a"] == ""), 50)
        self.assertEqual([row["a"] for row in rows if row["a"]][-1], "v150")
        self.assertEqual(sum(1 for row in rows if row["b"] == ""), 2)
        self.assertEqual(sum(1 for row in rows if row["c"] == ""), 198)
        self.assertEqual(self.column("one", "a"), ["x"], "a column is never empty in every row")


class KeyTest(Case):
    def test_a_key_from_a_range_is_unique(self):
        self.made("t,10,a,whole number,key,whole number,min=1; max=10,,",
                  "u,5,a,date,key,date,from=2024-01-01; to=2024-01-07,,",
                  "v,90,a,number,key,decimal,min=0; max=9.9; places=1,,")
        self.assertEqual(self.column("t", "a"), [str(n) for n in range(1, 11)])
        dates = self.column("u", "a")
        self.assertEqual((len(set(dates)), dates), (5, sorted(dates)))
        self.assertEqual(len(set(self.column("v", "a"))), 90)

    def test_a_composite_key_is_unique_as_a_pair(self):
        self.made("t,12,year,whole number,key,whole number,min=2023; max=2024,,",
                  "t,12,region,text,key,one of,values=N|S|E|W|C|X,,",
                  "t,12,target,number,measure,decimal,min=100; max=900,,")
        rows = self.table("t")
        self.assertEqual(len(set((row["year"], row["region"]) for row in rows)), 12)
        self.assertEqual([(row["year"], row["region"]) for row in rows][:7],
                         [("2023", r) for r in "NSEWCX"] + [("2024", "N")])

    def test_a_composite_key_of_two_references(self):
        self.made("a,20,id,whole number,key,sequence,,,",
                  "b,30,id,text,key,pattern,text=B{n:02d},,",
                  "link,200,a,whole number,key,reference,to=a.id,,",
                  "link,200,b,text,key,reference,to=b.id,,")
        rows = self.table("link")
        self.assertEqual(len(set((row["a"], row["b"]) for row in rows)), 200)
        self.assertTrue(set(row["a"] for row in rows) <= set(self.column("a", "id")))
        self.assertTrue(set(row["b"] for row in rows) <= set(self.column("b", "id")))

    def test_a_composite_key_with_a_sequence_in_it(self):
        self.made("t,50,line,whole number,key,sequence,,,", "t,50,kind,text,key,one of,values=a|b,,")
        rows = self.table("t")
        self.assertEqual(len(set((row["line"], row["kind"]) for row in rows)), 50)
        self.assertEqual(set(row["kind"] for row in rows), {"a", "b"})

    def test_a_key_that_is_also_a_reference(self):
        self.made("p,10,id,whole number,key,sequence,,,", "extra,6,id,whole number,key,reference,to=p.id,,")
        self.assertEqual(self.column("extra", "id"), sorted(set(self.column("extra", "id")), key=int))
        self.assertEqual(len(self.column("extra", "id")), 6)

    def test_a_key_that_cannot_give_enough_values(self):
        self.assertIn("line 3: the key of table 't' (a) can give 3 distinct values and the table has 4 rows",
                      self.refused("t,4,a,text,key,one of,values=x|y|z,,"))
        self.assertIn("line 3: the key of table 't' (a, b) can give 6 distinct values and the table has 7 rows",
                      self.refused("t,7,a,text,key,one of,values=x|y|z,,", "t,7,b,whole number,key,whole number,min=1; max=2,,"))
        self.assertIn("line 3: the key of table 't' (a) can give 1 distinct value and the table has 2 rows",
                      self.refused("t,2,a,text,key,constant,value=x,,"))
        self.assertIn("line 3: the key of table 't' (a) can give 1 distinct value and the table has 2 rows",
                      self.refused("t,2,a,text,key,pattern,text=same,,"))
        self.assertIn("line 3: the key of table 'c' (id) can give 2 distinct values and the table has 3 rows",
                      self.refused("c,3,id,whole number,key,reference,to=p.id,,", "p,2,id,whole number,key,sequence,,,"))
        self.assertIn("line 3: the key of table 't' (d) can give 2 distinct values and the table has 3 rows",
                      self.refused("t,3,d,date,key,sequence,start=9999-12-30,,"))


class SelfReferenceTest(Case):
    def test_a_table_can_refer_to_its_own_key_and_has_a_root(self):
        self.made("emp,300,id,text,key,pattern,text=E{n:03d},,",
                  "emp,300,name,text,attribute,pattern,text=Employee {n:03d},,",
                  "emp,300,manager,text,reference,reference,to=emp.id,,")
        rows = self.table("emp")
        self.assertEqual(rows[0]["manager"], "", "the first row is the root: it has no parent")
        self.assertEqual([row["id"] for row in rows if row["manager"] == ""], ["E001"])
        for row in rows[1:]:
            self.assertLess(row["manager"], row["id"], "a parent is always an earlier row, so there is no circle")
        self.assertGreater(len(set(row["manager"] for row in rows)), 50)

    def test_more_roots_with_a_share_of_empty_rows(self):
        self.made("emp,100,id,whole number,key,sequence,,,",
                  "emp,100,manager,whole number,reference,reference,to=emp.id,10%,")
        managers = self.column("emp", "manager")
        self.assertEqual(managers[0], "")
        self.assertIn(managers.count(""), (10, 11))

    def test_a_table_of_one_row_is_only_the_root(self):
        self.made("emp,1,id,whole number,key,sequence,,,", "emp,1,manager,whole number,reference,reference,to=emp.id,,")
        self.assertEqual(self.table("emp"), [{"id": "1", "manager": ""}])

    def test_what_a_self_reference_cannot_be(self):
        self.assertIn("line 3: t.id: a key cannot refer to its own table",
                      self.refused("t,3,id,whole number,key,reference,to=t.id,,"))
        self.assertIn("line 4: t.up: spread= does not apply to a reference to the table's own key",
                      self.refused("t,3,id,whole number,key,sequence,,,",
                                   "t,3,up,whole number,reference,reference,to=t.id; spread=even,,"))


class NameTest(Case):
    def test_names_and_values_with_commas_and_quotes(self):
        out = self.made('"Sales, ""Net""",3,"Id, ""the"" key",text,key,pattern,"text=K, ""{n}""",,"a note, with a comma"',
                        '"Sales, ""Net""",3,"Kind, sort",text,attribute,one of,"values=a, b|""c""",,',
                        'Lines.v2,6,"ref, up",text,reference,reference,"to=Sales, ""Net"".Id, ""the"" key",,')
        self.assertIn("dummy-Sales-Net.csv", out)
        self.assertEqual(self.files(), ["dummy-Lines-v2.csv", "dummy-Sales-Net.csv"])
        data = read(os.path.join(self.folder, "dummy-Sales-Net.csv")).decode("utf-8")
        self.assertTrue(data.startswith('"Id, ""the"" key","Kind, sort"\n"K, ""1""","'))
        self.assertEqual(set(self.column("Sales-Net", "Kind, sort")), {"a, b", '"c"'})
        self.assertEqual(set(self.column("Lines-v2", "ref, up")), {'K, "1"', 'K, "2"', 'K, "3"'})

    def test_names_outside_ascii(self):
        self.made(u"Caf\u00e9,2,Stra\u00dfe,text,key,pattern,text=\u00dcber {n},,")
        self.assertEqual(self.files(), ["dummy-Caf.csv"])
        self.assertEqual(read(os.path.join(self.folder, "dummy-Caf.csv")),
                         u'"Stra\u00dfe"\n"\u00dcber 1"\n"\u00dcber 2"\n'.encode("utf-8"))

    def test_two_tables_that_would_share_a_file(self):
        errors = self.refused("a b,1,x,text,key,constant,value=1,,", "A-B,1,x,text,key,constant,value=1,,",
                              "??,1,x,text,key,constant,value=1,,")
        self.assertIn("line 4: tables 'A-B' and 'a b' (line 3) would both be written to dummy-A-B.csv", errors)
        self.assertIn("line 5: the name of table '??' holds no letter or digit, so no file can be named after it", errors)

    def test_words_are_read_whatever_their_case_and_spacing(self):
        self.made("t,2, a ,Whole  Number,KEY,Sequence, START = 5 ; step=2 ; ,,",
                  "t,2,b,TRUE/FALSE,Attribute,ONE OF,values= true ,,")
        self.assertEqual(self.table("t"), [{"a": "5", "b": "true"}, {"a": "7", "b": "true"}])

    def test_a_mark_at_the_start_and_windows_line_ends_change_nothing(self):
        rows = ["t,50,a,whole number,key,sequence,,,", "t,50,b,text,attribute,one of,values=x|y,,", "",
                "# a comment between rows", "t,50,c,number,measure,decimal,min=0; max=1,,"]
        self.spec(*rows)
        self.assertEqual(self.run_it()[0], 0)
        plain = read(os.path.join(self.folder, "dummy-t.csv"))
        self.spec(*rows, mark=b"\xef\xbb\xbf", end="\r\n")
        self.assertEqual(self.run_it()[0], 0)
        self.assertEqual(read(os.path.join(self.folder, "dummy-t.csv")), plain)
        self.assertNotIn(b"\r", plain)

    def test_short_rows_are_filled_up(self):
        self.made("t,2,a,whole number,key,sequence", "t,2,b,text,attribute,constant,value=x")
        self.assertEqual(self.table("t"), [{"a": "1", "b": "x"}, {"a": "2", "b": "x"}])


class ProblemTest(Case):
    """Every problem of a specification is reported with its line, all at once, and nothing is written."""

    GOOD = "p,5,id,whole number,key,sequence,,,"       # line 3 of every specification below

    def one(self, row, expected, line=4):
        errors = self.refused(self.GOOD, *([row] if isinstance(row, str) else row))
        self.assertIn("line %d: %s" % (line, expected), errors)
        self.assertTrue(errors[0].startswith("error: "))
        self.assertTrue(errors[0].endswith("has %d problem%s; nothing was written"
                                           % (len(errors) - 1, "" if len(errors) == 2 else "s")), errors[0])
        return errors

    def test_the_first_line(self):
        for first in ("table data", "# a comment that does not say it", HEADER):
            self.spec(self.GOOD, first=first)
            code, out, err = self.run_it()
            self.assertEqual(code, 2)
            self.assertIn("line 1: the first line must be a comment that says the data is invented", err)
        self.spec(self.GOOD, first="# INVENTED data")
        self.assertEqual(self.run_it()[0], 0)

    def test_the_header(self):
        errors = self.refused(self.GOOD, header="table,rows,column,type,role,rule,arguments,empty")
        self.assertEqual(errors[1:], ["line 2: the header must be exactly: " + HEADER])
        self.spec()
        self.assertIn("the specification has no rows", self.run_it()[2])
        with open(os.path.join(self.folder, "spec.csv"), "w") as handle:
            handle.write("")
        code, out, err = self.run_it()
        self.assertEqual(code, 2)
        self.assertIn("line 1: the first line must be", err)
        self.assertIn("line 1: the specification has no header and no rows", err)

    def test_unknown_words(self):
        self.one("t,5,a,string,attribute,constant,value=x,,", "t.a: unknown type 'string' (the types: text, whole number, "
                 "number, date, date and time, true/false)")
        self.one("t,5,a,text,dimension,constant,value=x,,", "t.a: unknown role 'dimension' (the roles: key, reference, "
                 "level, measure, attribute)")
        self.one("t,5,a,text,attribute,random,,,", "t.a: unknown rule 'random' (the rules: sequence, one of, whole number, "
                 "decimal, date, date and time, pattern, constant, determined by, date part, reference)")
        self.one("t,5,a,text,attribute,reference,to=p.id; spread=flat,,", "t.a: the rule is reference, so the role must be "
                 "reference (or key, for a key that is also a reference), not attribute")
        self.one("t,5,a,whole number,reference,reference,to=p.id; spread=flat,,",
                 "t.a: unknown spread 'flat' (the spreads: even, random, skewed)")
        self.one(["t,5,d,date,key,sequence,start=2024-01-01,,", "t,5,b,text,attribute,date part,column=d; part=week,,"],
                 "t.b: unknown part 'week' (the parts: year, quarter, month, day, weekday, month name, weekday name, "
                 "year-month, year-quarter)", line=5)

    def test_row_counts(self):
        for rows in ("0", "-5", "many", "2.5", ""):
            self.one("t,%s,a,text,attribute,constant,value=x,," % rows,
                     "the row count of table 't' is '%s': it must be a whole number above 0" % rows)
        self.one(["t,5,a,text,attribute,constant,value=x,,", "t,6,b,text,attribute,constant,value=x,,"],
                 "the row count of table 't' is 6 here and 5 on line 4: it must be the same on every row of the table",
                 line=5)
        self.one("t,5000001,a,text,attribute,constant,value=x,,", "the row count of table 't' is 5000001: at most 5000000")

    def test_duplicate_column(self):
        self.one(["t,5,a,text,attribute,constant,value=x,,", "t,5,a,text,attribute,constant,value=y,,"],
                 "duplicate column: 'a' of table 't' is already on line 4", line=5)

    def test_cells(self):
        self.one("t,5,a,text,attribute,constant,value=x,,a note, with a comma",
                 "this row has 10 cells and the header has 9: a value that holds a comma must stand in double quotes")
        self.one("t,5,a,text", "this row has 4 cells and the header has 9: a value that holds a comma must stand in "
                 "double quotes")
        self.one('t,5,a,text,attribute,constant,"value=x,,', "this line is not CSV: a double quote is opened and not "
                 "closed, or stands inside a value without being doubled")
        self.one(",5,a,text,attribute,constant,value=x,,", "the table and the column must both be named")
        self.one("t,5,,text,attribute,constant,value=x,,", "the table and the column must both be named")

    def test_a_row_that_cannot_be_read_does_not_hide_or_add_problems(self):
        errors = self.refused("d,5,id,whole number,key,sequence,,,a note, with a comma",
                              "f,5,d,whole number,reference,reference,to=d.id,,",
                              "f,5,e,whole number,reference,reference,to=d.other,,")
        self.assertEqual(len(errors), 3)
        self.assertIn("line 5: f.e: it refers to 'd.other', and table 'd' has no column 'other' in the specification",
                      errors)

    def test_arguments(self):
        self.one("t,5,a,text,attribute,constant,x,,", "t.a: argument 'x' is not written as name=value")
        self.one("t,5,a,text,attribute,constant,value=x; size=3,,", "t.a: rule 'constant' has no argument 'size' "
                 "(it takes: value)")
        self.one("t,5,a,text,attribute,constant,value=x; value=y,,", "t.a: argument 'value' is given twice")
        self.one("t,5,a,text,attribute,constant,,,", "t.a: rule 'constant' needs the argument value=")
        self.one("t,5,a,whole number,measure,whole number,min=1,,", "t.a: rule 'whole number' needs the argument max=")
        self.one("t,5,a,text,attribute,pattern,,,", "t.a: rule 'pattern' needs the argument text=")
        self.one("t,5,a,whole number,reference,reference,,,", "t.a: rule 'reference' needs the argument to=")

    def test_a_list_with_no_values(self):
        self.one("t,5,a,text,attribute,one of,,,", "t.a: rule 'one of' has no values: write them as values=A|B|C")
        self.one("t,5,a,text,attribute,one of,values=,,", "t.a: rule 'one of' has no values: write them as values=A|B|C")
        self.one("t,5,a,text,attribute,one of,values=a||b,,", "t.a: values holds an empty value (two | together, or one "
                 "at an end)")
        self.one("t,5,a,text,attribute,one of,values=a|b|a,,", "t.a: 'a' is listed twice in values")
        self.one("t,5,a,whole number,attribute,one of,values=1|two,,", "t.a: 'two' in values is not of type whole number")
        self.one("t,5,a,date,attribute,one of,values=2024-02-30,,", "t.a: '2024-02-30' in values is not of type date")
        self.one("t,5,a,true/false,attribute,one of,values=yes|no,,", "t.a: 'yes' in values is not of type true/false")
        self.one("t,5,a,text,attribute,one of,values=a|b; weights=1,,", "t.a: there are 2 values and 1 weights")
        self.one("t,5,a,text,attribute,one of,values=a|b; weights=1|0,,", "t.a: every weight must be a whole number of 1 "
                 "or more")

    def test_ranges(self):
        self.one("t,5,a,whole number,measure,whole number,min=9; max=1,,", "t.a: bad range: min=9 is above max=1")
        self.one("t,5,a,whole number,measure,whole number,min=1.5; max=3,,", "t.a: min=1.5: it must be a whole number")
        self.one("t,5,a,number,measure,decimal,min=2.5; max=1,,", "t.a: bad range: min=2.5 is above max=1")
        self.one("t,5,a,number,measure,decimal,min=low; max=1,,", "t.a: min=low: it must be a number, written like 12 "
                 "or 12.50")
        self.one("t,5,a,number,measure,decimal,min=0.125; max=1,,", "t.a: min=0.125 has more decimal places than places=2")
        self.one("t,5,a,number,measure,decimal,min=0; max=1; places=11,,", "t.a: places=11: at most 10")
        self.one("t,5,a,number,measure,decimal,min=0; max=1; places=-1,,", "t.a: places=-1: it must be a whole number of 0 "
                 "or more")
        self.one("t,5,a,date,attribute,date,from=2024-12-31; to=2024-01-01,,",
                 "t.a: the date range is the wrong way round: from=2024-12-31 is after to=2024-01-01")
        self.one("t,5,a,date and time,attribute,date and time,from=2024-01-01 10:00:00; to=2024-01-01 09:59:59,,",
                 "t.a: the date and time range is the wrong way round: from=2024-01-01 10:00:00 is after "
                 "to=2024-01-01 09:59:59")
        self.one("t,5,a,date,attribute,date,from=01/02/2024; to=2024-01-01,,", "t.a: from=01/02/2024: it must be written "
                 "YYYY-MM-DD")
        self.one("t,5,a,date,attribute,date,from=2024-01-01; to=2024-02-30,,", "t.a: to=2024-02-30: it must be written "
                 "YYYY-MM-DD")
        self.one("t,5,a,date and time,attribute,date and time,from=noon; to=2024-01-01,,",
                 "t.a: from=noon: it must be written YYYY-MM-DD HH:MM:SS (or YYYY-MM-DD)")
        self.one("t,5,a,date,attribute,sequence,start=9999-12-30,,", "t.a: a sequence of 5 dates from 9999-12-30 runs past "
                 "the year 9999")

    def test_a_rule_that_cannot_fill_the_type(self):
        self.one("t,5,a,text,attribute,whole number,min=1; max=2,,", "t.a: rule 'whole number' cannot fill a column of "
                 "type text (it fills: whole number, number)")
        self.one("t,5,a,whole number,attribute,decimal,min=1; max=2,,", "t.a: rule 'decimal' cannot fill a column of type "
                 "whole number (it fills: number)")
        self.one("t,5,a,date and time,attribute,date,from=2024-01-01; to=2024-01-02,,", "t.a: rule 'date' cannot fill a "
                 "column of type date and time (it fills: date)")
        self.one("t,5,a,whole number,attribute,pattern,text={n},,", "t.a: rule 'pattern' cannot fill a column of type "
                 "whole number (it fills: text)")
        self.one("t,5,a,true/false,attribute,sequence,,,", "t.a: rule 'sequence' cannot fill a column of type true/false "
                 "(it fills: whole number, number, text, date)")
        self.one("t,5,a,whole number,attribute,constant,value=x,,", "t.a: value=x is not of type whole number")
        self.one("t,5,a,text,measure,constant,value=x,,", "t.a: a measure is of type whole number or number, not text")

    def test_sequences_and_patterns(self):
        self.one("t,5,a,whole number,attribute,sequence,step=0,,", "t.a: step=0: it must be a whole number of 1 or more")
        self.one("t,5,a,whole number,attribute,sequence,start=a,,", "t.a: start=a: it must be a whole number")
        self.one("t,5,a,date,attribute,sequence,,,", "t.a: a sequence of dates needs start=YYYY-MM-DD")
        self.one("t,5,a,whole number,attribute,sequence,pattern=X{n},,", "t.a: pattern= is for a sequence of type text")
        self.one("t,5,a,text,attribute,sequence,pattern=X,,", "t.a: the pattern of a sequence must hold {n} (or {n:04d})")
        self.one("t,5,a,text,attribute,pattern,text=X{name},,", "t.a: in a pattern only {n} and {n:04d} may stand in braces")
        self.one("t,5,a,text,attribute,sequence,pattern=X{n:x},,", "t.a: in a pattern only {n} and {n:04d} may stand in "
                 "braces")

    def test_references(self):
        self.one("t,5,a,whole number,reference,reference,to=q.id,,",
                 "t.a: it refers to 'q.id', and the specification has no table 'q'")
        self.one("t,5,a,whole number,reference,reference,to=P.id,,", "t.a: it refers to 'P.id', and the specification has "
                 "no table 'P' (there is a table 'p': names must match letter for letter)")
        self.one("t,5,a,whole number,reference,reference,to=p.code,,",
                 "t.a: it refers to 'p.code', and table 'p' has no column 'code' in the specification")
        self.one("t,5,a,whole number,reference,reference,to=p,,", "t.a: to=p is not written table.column")
        self.one(["p,5,name,text,attribute,pattern,text=P{n},,", "t,5,a,text,reference,reference,to=p.name,,"],
                 "t.a: it refers to 'p.name', which is not a key (its role is attribute)", line=5)
        self.one("t,5,a,text,reference,reference,to=p.id,,",
                 "t.a: its type is text and the key it refers to, 'p.id', is of type whole number")
        self.one("t,5,a,whole number,reference,sequence,,,", "t.a: the role is reference, so the rule must be reference "
                 "(with to=table.column), not 'sequence'")
        self.one(["two,4,x,whole number,key,whole number,min=1; max=2,,", "two,4,y,whole number,key,whole number,min=1; max=2,,",
                  "t,5,a,whole number,reference,reference,to=two.x,,"],
                 "t.a: it refers to 'two.x', which is one part of a key of 2 columns: a reference needs a table whose key "
                 "is one column", line=6)

    def test_tables_in_a_circle(self):
        errors = self.refused("a,5,id,whole number,key,sequence,,,",
                              "a,5,b,whole number,reference,reference,to=b.id,,",
                              "b,5,id,whole number,key,sequence,,,",
                              "b,5,c,whole number,reference,reference,to=c.id,,",
                              "c,5,id,whole number,key,sequence,,,",
                              "c,5,a,whole number,reference,reference,to=a.id,,",
                              "c,5,self,whole number,reference,reference,to=c.id,,",
                              "leaf,5,a,whole number,reference,reference,to=a.id,,",
                              "root,5,id,whole number,key,sequence,,,",
                              "a,5,root,whole number,reference,reference,to=root.id,,")
        self.assertEqual(errors[1:], ["line 4: tables refer to each other in a circle, so none can be filled first: "
                                      "a, b, c (the references are on lines 4, 6, 8)"])

    def test_keys_and_empty(self):
        self.one("t,5,a,whole number,key,sequence,,10%,", "t.a: a key is never empty: leave the cell 'empty' empty")
        for empty in ("0%", "100%", "half", "10", "0.5"):
            self.one("t,5,a,text,attribute,constant,value=x,%s," % empty, "t.a: empty is '%s': leave it empty for a column "
                     "that is never empty, or write a share from 1%% to 99%%" % empty)
        self.one(["t,5,a,text,attribute,one of,values=x|y,,", "t,5,b,text,key,determined by,column=a; values=p|q,,"],
                 "t.b: a key cannot have the rule 'determined by'", line=5)
        self.one(["t,5,a,text,attribute,one of,values=x|y,,", "t,5,b,text,level,determined by,column=a; values=p|q,5%,"],
                 "t.b: a column with the rule 'determined by' is empty exactly where the column it follows is empty: "
                 "leave the cell 'empty' empty", line=5)

    def test_determined_by_and_date_part(self):
        city = "t,5,city,text,level,one of,values=a|b,,"
        self.one("t,5,s,text,level,determined by,column=city; values=x,,",
                 "t.s: it follows column 'city', and table 't' has no such column")
        self.one("t,5,s,text,level,determined by,column=s; values=x,,", "t.s: it cannot follow itself")
        self.one([city, "t,5,s,text,level,determined by,column=city,,"], "t.s: rule 'determined by' needs either "
                 "values=A|B|C or map=child>parent|child>parent, and not both", line=5)
        self.one([city, "t,5,s,text,level,determined by,column=city; values=x; map=a>x|b>x,,"], "t.s: rule 'determined by' "
                 "needs either values=A|B|C or map=child>parent|child>parent, and not both", line=5)
        self.one([city, "t,5,s,text,level,determined by,column=city; map=a>x,,"], "t.s: map gives no parent for: b", line=5)
        self.one([city, "t,5,s,text,level,determined by,column=city; map=a>x|b>x|c>y,,"],
                 "t.s: map names 'c', which is not a value of 'city'", line=5)
        self.one([city, "t,5,s,text,level,determined by,column=city; map=a>x|b>x|a>y,,"],
                 "t.s: map gives 'a' two parents", line=5)
        self.one([city, "t,5,s,text,level,determined by,column=city; map=a>x|b,,"],
                 "t.s: 'b' in map is not written child>parent", line=5)
        self.one([city, "t,5,s,whole number,level,determined by,column=city; map=a>1|b>x,,"],
                 "t.s: 'b>x' in map: 'x' is not of type whole number", line=5)
        self.one(["t,5,n,text,level,pattern,text=N{n},,", "t,5,s,text,level,determined by,column=n; map=N1>x,,"],
                 "t.s: map= needs the values of 'n' to be listed (rule one of, constant or determined by); use values= to "
                 "have parents given out by the tool", line=5)
        errors = self.one(["t,5,x,text,level,determined by,column=y; values=a,,",
                           "t,5,y,text,level,determined by,column=x; values=a,,"],
                          "t.x: it follows columns that follow it: x, y")
        self.assertIn("line 5: t.y: it follows columns that follow it: x, y", errors)
        self.one([city, "t,5,m,text,attribute,date part,column=city; part=month name,,"], "t.m: a date part is taken from a "
                 "column of type date or date and time, and 'city' is of type text", line=5)
        self.one(["t,5,d,date,attribute,sequence,start=2024-01-01,,", "t,5,m,whole number,attribute,date part,column=d; part=month name,,"],
                 "t.m: part 'month name' cannot fill a column of type whole number (it fills: text)", line=5)

    def test_every_problem_is_reported_at_once_and_what_was_there_is_left(self):
        old = os.path.join(self.folder, "dummy-p.csv")
        with open(old, "w") as handle:
            handle.write("from an earlier run")
        self.spec(self.GOOD,
                  "t,0,a,string,attribute,constant,value=x,,",
                  "t,5,b,text,attribute,one of,,,",
                  "t,5,c,whole number,measure,whole number,min=5; max=1,,",
                  "t,5,d,date,attribute,date,from=2024-02-01; to=2024-01-01,,",
                  "t,5,e,whole number,reference,reference,to=nowhere.id,,",
                  "t,5,c,text,attribute,nonsense,,,",
                  "k,9,id,text,key,one of,values=a|b,,")
        code, out, err = self.run_it()
        self.assertEqual((code, out), (2, ""))
        lines = err.splitlines()
        self.assertTrue(lines[0].endswith("spec.csv has 8 problems; nothing was written"), lines[0])
        self.assertEqual([line.split(":")[0] for line in lines[1:]],
                         ["line 4", "line 4", "line 5", "line 6", "line 7", "line 8", "line 9", "line 10"])
        self.assertEqual(read(old), b"from an earlier run")


class CommandTest(Case):
    STAR = ["d,4,id,text,key,one of,values=N|S|E|W,,",
            "p,10,id,whole number,key,sequence,,,",
            "f,100,d,text,reference,reference,to=d.id,,",
            "f,100,p,whole number,reference,reference,to=p.id,,",
            "f,100,v,number,measure,decimal,min=0; max=10,,"]

    def test_unknown_area(self):
        code, out, err = run("--area", "No Such Area", "--artifacts", self.artifacts)
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(err.count("\n"), 1)
        self.assertIn("error: there is no specification for 'No Such Area': it must be at", err)
        self.assertIn(os.path.join(self.artifacts, "subject-areas", "no-such-area", "code", "dummy-data", "spec.csv"), err)

    def test_usage(self):
        self.assertEqual(run()[0], 2)
        self.assertIn("dummy-data needs --area", run()[2])
        self.assertIn("takes no other argument: extra", run("--area", "sales", "extra")[2])
        self.assertIn("--area needs a value", run("--area")[2])
        code, out, err = run("--help")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("usage: python tools/kb.py dummy-data", out)
        self.spec(*self.STAR)
        for scale in ("0", "-1", "x", "1e3", ""):
            code, out, err = self.run_it("--rows-scale", scale)
            self.assertEqual(code, 2)
            self.assertIn("--rows-scale is a number above 0", err)
        self.assertEqual(self.files(), [])

    def test_the_area_by_its_name_or_by_its_folder(self):
        self.spec(*self.STAR)
        self.assertEqual(run("--area", "Sales", "--artifacts", self.artifacts)[0], 0)
        self.assertEqual(run("--area", "  SALES!", "--artifacts", self.artifacts)[0], 0)
        odd = os.path.join(self.artifacts, "subject-areas", "Odd_Folder", "code", "dummy-data")
        os.makedirs(odd)
        shutil.copy(os.path.join(self.folder, "spec.csv"), odd)
        self.assertEqual(run("--area", "Odd_Folder", "--artifacts", self.artifacts)[0], 0)
        self.assertTrue(os.path.isfile(os.path.join(odd, "dummy-f.csv")))
        self.assertEqual(run("--area", "../sales", "--artifacts", self.artifacts)[0], 0, "read as a name, not as a path")

    def test_no_knowledge_base_is_needed_or_touched(self):
        self.spec(*self.STAR)
        tool = os.path.join(HERE, "kb.py")
        done = subprocess.run([sys.executable, tool, "dummy-data", "--area", "sales"], cwd=self.work,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual((done.returncode, done.stderr), (0, b""), done.stdout)
        self.assertNotIn(b"\r", done.stdout)
        self.assertTrue(done.stdout.endswith(b"dummy data: invented values, not from OBIEE\n"))
        self.assertEqual(sorted(os.listdir(self.work)), ["artifacts"], "no knowledge folder was made")
        first = read(os.path.join(self.folder, "dummy-f.csv"))
        done = subprocess.run([sys.executable, tool, "dummy-data", "--area", "sales", "--knowledge",
                               os.path.join(self.work, "nowhere")], cwd=self.work, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(read(os.path.join(self.folder, "dummy-f.csv")), first)
        self.assertEqual(sorted(os.listdir(self.work)), ["artifacts"])

    def test_the_module_knows_nothing_of_the_knowledge_base(self):
        with open(os.path.join(HERE, "kb_dummy.py"), "r", encoding="ascii") as handle:
            source = handle.read()
        for word in ("sqlite", "open_database", "paths.knowledge", "paths.csv", "paths.database", "paths.areas"):
            self.assertNotIn(word, source)

    def test_files_of_tables_no_longer_in_the_specification_are_removed(self):
        self.spec(*self.STAR)
        self.assertEqual(self.run_it()[0], 0)
        for name in ("dummy-old.csv", "dummy-notes.txt", "other.csv", "Dummy-x.csv"):
            with open(os.path.join(self.folder, name), "w") as handle:
                handle.write("x")
        os.mkdir(os.path.join(self.folder, "dummy-folder.csv"))
        os.mkdir(os.path.join(self.folder, "deeper"))
        with open(os.path.join(self.folder, "deeper", "dummy-deep.csv"), "w") as handle:
            handle.write("x")
        self.spec(*self.STAR[1:2])
        code, out, err = self.run_it()
        self.assertEqual(code, 0)
        self.assertEqual([line for line in out.splitlines() if line.startswith("removed")],
                         ["removed: dummy-d.csv (its table is no longer in the specification)",
                          "removed: dummy-f.csv (its table is no longer in the specification)",
                          "removed: dummy-old.csv (its table is no longer in the specification)"])
        self.assertEqual(self.files(), ["Dummy-x.csv", "deeper", "dummy-folder.csv", "dummy-notes.txt", "dummy-p.csv",
                                        "other.csv"])
        self.assertTrue(os.path.isfile(os.path.join(self.folder, "deeper", "dummy-deep.csv")))

    def test_rows_scale(self):
        self.spec(*self.STAR)
        code, out, err = self.run_it("--rows-scale", "10")
        self.assertEqual(code, 0, err)
        lines = out.splitlines()
        self.assertIn("dummy-d.csv  4 rows, 1 columns  (its key gives no more)", lines)
        self.assertIn("dummy-p.csv  100 rows, 1 columns", lines)
        self.assertIn("dummy-f.csv  1000 rows, 3 columns", lines)
        self.assertIn("tables: 3, with 1104 rows (row counts times 10)", lines)
        rows = self.table("f")
        self.assertEqual(len(rows), 1000)
        self.assertEqual(set(row["d"] for row in rows), {"N", "S", "E", "W"})
        self.assertEqual(set(row["p"] for row in rows), set(str(n) for n in range(1, 101)))
        code, out, err = self.run_it("--rows-scale", "0.25")
        self.assertEqual(code, 0, err)
        self.assertEqual((len(self.table("d")), len(self.table("p")), len(self.table("f"))), (1, 2, 25))
        self.assertTrue(set(self.column("f", "p")) <= {"1", "2"})
        self.assertEqual(self.run_it("--rows-scale", "0.0001")[0], 0)
        self.assertEqual((len(self.table("d")), len(self.table("p")), len(self.table("f"))), (1, 1, 1))

    def test_rows_scale_holds_a_key_that_is_a_reference_and_a_composite_key(self):
        self.spec("p,3,id,text,key,one of,values=a|b|c,,",
                  "x,3,id,text,key,reference,to=p.id,,",
                  "pair,9,p,text,key,reference,to=p.id,,",
                  "pair,9,n,whole number,key,whole number,min=1; max=4,,")
        code, out, err = self.run_it("--rows-scale", "5")
        self.assertEqual(code, 0, err)
        self.assertEqual((len(self.table("p")), len(self.table("x"))), (3, 3))
        pairs = self.table("pair")
        self.assertEqual((len(pairs), len(set((row["p"], row["n"]) for row in pairs))), (12, 12))

    def test_rows_scale_past_the_most_rows(self):
        self.spec("t,1000000,id,whole number,key,sequence,,,")
        code, out, err = self.run_it("--rows-scale", "6")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("line 3: table 't' would get 6000000 rows: at most 5000000", err)

    def test_data_that_fails_a_check_is_not_written(self):
        self.spec(*self.STAR)
        self.assertEqual(self.run_it()[0], 0)
        before = dict((name, read(os.path.join(self.folder, name))) for name in self.files())
        generate = kb_dummy.generate

        def broken(tables):
            data = generate(tables)
            data["p"][0][1] = data["p"][0][0]
            data["f"][0][5] = "Z"
            return data

        kb_dummy.generate = broken
        try:
            code, out, err = self.run_it()
        finally:
            kb_dummy.generate = generate
        self.assertEqual((code, err), (3, ""))
        lines = out.splitlines()
        self.assertTrue(lines[0].endswith("failed 3 checks; nothing was written, and files from an earlier run were "
                                          "left as they were"), lines[0])
        self.assertEqual(lines[1:], ["failed: the key of table 'p' (id) repeats: 1 in rows 1 and 2",
                                     "failed: f.d refers to d.id and 1 of its values are not there: first 'Z' in row 6",
                                     "failed: f.p refers to p.id and 10 of its values are not there: first '2' in row %d"
                                     % (self.column("f", "p").index("2") + 1)])
        self.assertEqual(dict((name, read(os.path.join(self.folder, name))) for name in self.files()), before)


class CheckTest(Case):
    """The checks made on the data before it is written, each on data broken by hand."""

    def data(self, *rows):
        tables, problems = kb_dummy.parse("\n".join([FIRST, HEADER] + list(rows)) + "\n")
        self.assertEqual(problems, [])
        self.assertEqual(kb_dummy.scale_rows(tables, None), [])
        data = kb_dummy.generate(tables)
        self.assertEqual(kb_dummy.check(tables, data), [])
        return tables, data

    def test_a_composite_key_that_repeats(self):
        tables, data = self.data("t,4,a,text,key,one of,values=x|y,,", "t,4,b,whole number,key,whole number,min=1; max=2,,")
        data["t"][0][3], data["t"][1][3] = data["t"][0][0], data["t"][1][0]
        self.assertEqual(kb_dummy.check(tables, data), ["the key of table 't' (a, b) repeats: x / 1 in rows 1 and 4"])

    def test_an_empty_table_and_an_empty_cell(self):
        tables, data = self.data("t,3,a,whole number,key,sequence,,,", "t,3,b,text,attribute,constant,value=x,,",
                                 "t,3,c,text,attribute,constant,value=x,50%,")
        data["t"][1][2] = ""
        data["t"][2][0] = data["t"][2][1] = data["t"][2][2] = ""
        self.assertEqual(kb_dummy.check(tables, data), ["t.b is never to be empty and is empty in row 3"])
        self.assertEqual(kb_dummy.check(tables, {"t": [[], [], []]}), ["table 't' is empty"])

    def test_a_hierarchy_that_does_not_roll_up(self):
        tables, data = self.data("t,6,city,text,level,one of,values=a|b,,",
                                 "t,6,state,text,level,determined by,column=city; map=a>X|b>Y,,")
        at = data["t"][0].index("a")
        last = len(data["t"][0]) - 1 - data["t"][0][::-1].index("a")
        data["t"][1][last] = "Y"
        self.assertEqual(kb_dummy.check(tables, data), ["the hierarchy city -> t.state does not roll up: 'a' has both 'X' "
                                                       "and 'Y' (row %d)" % (last + 1)])
        data["t"][1][last] = "X"
        data["t"][1][at] = ""
        self.assertEqual(kb_dummy.check(tables, data), ["the hierarchy city -> t.state has an orphan: 'a' in row %d has no "
                                                       "value of state" % (at + 1)])

    def test_a_self_reference_that_does_not_resolve(self):
        tables, data = self.data("t,4,id,whole number,key,sequence,,,", "t,4,up,whole number,reference,reference,to=t.id,,")
        data["t"][1][3] = "99"
        self.assertEqual(kb_dummy.check(tables, data), ["t.up refers to t.id and 1 of its values are not there: first '99' "
                                                       "in row 4"])


class LargeTest(Case):
    def test_a_table_of_100000_rows(self):
        self.spec("p,500,id,whole number,key,sequence,,,",
                  "p,500,brand,text,level,one of,values=b1|b2|b3|b4|b5|b6|b7|b8,,",
                  "p,500,group,text,level,determined by,column=brand; values=g1|g2|g3,,",
                  "f,100000,id,text,key,sequence,pattern=F{n:07d},,",
                  "f,100000,p,whole number,reference,reference,to=p.id; spread=skewed,,",
                  "f,100000,day,date,attribute,date,from=2020-01-01; to=2024-12-31,,",
                  "f,100000,at,date and time,attribute,date and time,from=2020-01-01; to=2024-12-31 23:59:59,,",
                  "f,100000,qty,whole number,measure,whole number,min=1; max=100,,",
                  "f,100000,amount,number,measure,decimal,min=0; max=99999.99,,",
                  "f,100000,note,text,attribute,one of,values=a|b|c; weights=5|3|1,40%,",
                  "f,100000,month,text,level,date part,column=day; part=year-month,,")
        started = time.time()
        code, out, err = self.run_it()
        taken = time.time() - started
        self.assertEqual(code, 0, err)
        self.assertIn("dummy-f.csv  100000 rows, 8 columns", out)
        sys.stderr.write("[100000 rows of 8 columns: %.1f s] " % taken)
        self.assertLess(taken, 60)
        with open(os.path.join(self.folder, "dummy-f.csv"), "rb") as handle:
            self.assertEqual(sum(1 for _ in handle), 100001)


if __name__ == "__main__":
    unittest.main()
