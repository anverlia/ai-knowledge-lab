"""Counterfactual pairs: does a fixed generator follow a changed condition?"""
from pathlib import Path
import re
import sys
from core import save
from extra import Generator

# Both variants contain both answers. Only the queried population/condition changes.
CASES=[
    ("returns","For sealed equipment the deadline is {} days. For opened equipment it is {} days.",
     "How many days are allowed for opened equipment?","7","30"),
    ("receipts","For rail travel the minimum is {} receipts. For ferry travel it is {} receipts.",
     "How many receipts are required for ferry travel?","2","4"),
    ("booking","Large meeting rooms require {} hours of notice. Small rooms require {} hours of notice.",
     "How many hours of notice for a small room?","48","6"),
    ("archive","Keep draft records for {} months and approved records for {} months.",
     "How many months are approved records retained?","3","24"),
    ("translation","Delivery takes {} days for French and {} days for Portuguese.",
     "How many days does delivery take for Portuguese?","4","9"),
    ("passes","Staff may request {} passes. Visitors may request {} passes.",
     "How many passes may a visitor request?","5","1"),
    ("loan","The standard loan lasts {} days. A renewal lasts {} days.",
     "How many days is a renewal?","21","14"),
    ("forms","Signed forms must use desk {}. Forms that are not signed must use desk {}.",
     "Which desk number accepts forms that are not signed?","12","17"),
]
def main(cache,out):
    model=Generator(cache)
    rows=[]
    for cid,template,question,x,y in CASES:
        for a,b in [(x,y),(y,x)]:
            passage=template.format(a,b)
            prediction=model.answer(question,passage)
            values=re.findall(r"\b\d+\b",prediction)
            # A number plus its unit is accepted; listing both values is ambiguous.
            rows.append(dict(case=cid,evidence=passage,question=question,gold=b,
                             answer=prediction,correct=values==[b]))
    result={"right":sum(r["correct"] for r in rows),
            "both":sum(all(r["correct"] for r in rows if r["case"]==c[0]) for c in CASES),
            "total_pairs":len(CASES),"rows":rows}
    save(out/"conditions.json",result)
    print(result["right"],result["both"])
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
