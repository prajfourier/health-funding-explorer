#!/usr/bin/env python3
"""Generate a clearly synthetic fixture to exercise the explorer without an API."""
import json, random
from pathlib import Path
random.seed(27)
funders = ["Demo Foundation A", "Demo Research Council B", "Demo Health Agency C", "Demo Philanthropic Fund D"]
topics = ["Maternal and Child Health","Digital Health and Informatics","Infectious Disease","Primary Care and Health Systems","Noncommunicable Disease","Surgical Care"]
countries = ["NP","IN","BD","KE","ZA","GB","US","DE","BR"]
weights = [3,8,5,6,7,16,21,12,5]
rows=[]
for i in range(1,181):
    topic=random.choice(topics)
    country=random.choices(countries,weights)[0] if random.random()>.18 else None
    if country and random.random()<.05:
        country="Multiple"
    amount=round(random.uniform(2500,500000),0) if random.random()>.27 else None
    rows.append({
        "id":f"DEMO-{i:03}","title":f"Synthetic {topic} award {i:03}",
        "funder":random.choice(funders),"funder_id":None,"funder_award_id":None,
        "year":random.choice([2020,2021,2022,2023,2024,2025,None]),
        "amount_usd":amount, "amount_usd_basis":"Synthetic" if amount is not None else None,
        "country":country,"country_basis":"Synthetic geography" if country else None,
        "topic":topic if random.random()>.12 else None,"field":None,"domain":None,
        "provenance":"synthetic_fixture", "scope":random.choice([True,True,True,None]),
        "linked_outputs":random.randrange(0,12),"child_award":random.random()<.07,"source_url":None
    })
data={"schema_version":"1.0","dataset_type":"synthetic_demo","generated_at":None,
      "source":"Synthetic fixture (not OpenAlex)","query":None,
      "notes":"All records and values are fictional, for software demonstration and testing only. Do not cite these statistics as research findings.",
      "records":rows}
root=Path(__file__).resolve().parents[1]
(root/"data"/"demo.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
