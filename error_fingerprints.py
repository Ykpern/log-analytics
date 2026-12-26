"""Normalized error grouping and service concentration analysis."""

import re
from collections import Counter,defaultdict

def fingerprint(message):
    value=re.sub(r"\b[0-9a-fA-F]{8,}\b","<id>",message.lower())
    value=re.sub(r"\b\d+\b","<number>",value)
    return " ".join(value.split())

def analyze(data):
    groups=defaultdict(Counter)
    count=0
    for row in data["events"]:
        if row["level"].upper() not in {"ERROR","CRITICAL"}: continue
        count+=1
        groups[fingerprint(row["message"])][row["service"]]+=1
    ranked=[]
    for message,services in groups.items():
        total=sum(services.values())
        ranked.append({"fingerprint":message,"occurrences":total,"services":dict(services),
                       "error_share":round(total/max(1,count),4)})
    ranked.sort(key=lambda x:(-x["occurrences"],x["fingerprint"]))
    return {"groups":ranked,"error_events":count}
