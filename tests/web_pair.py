# Helper for test_web.js: "make FILE" writes a diary with the Linux code; "read FILE PASSWORD" prints one.
import json
import os
import sys
import datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import diary_core as core
d = core.Diary(sys.argv[2])
if sys.argv[1] == "make":
    code = d.create("Rosé garden")
    d.set_page(datetime.date(2027, 1, 1), "Snow \u2603 today")
    d.save()
    day = datetime.date(2027, 1, 1)
    quotes = [core.quote_for(day + datetime.timedelta(days=i)) for i in range(1461)]
    b = {"name": "Joe  Ray", "month": 2, "day": 29, "year": 1960, "warn": "both"}
    print(json.dumps({"code": code, "quotes": quotes, "entry": core.tc_entry(b, "Carol", day), "last": d.last_day.isoformat()}))
else:
    d.unlock(sys.argv[3])
    print(json.dumps(d.data))
