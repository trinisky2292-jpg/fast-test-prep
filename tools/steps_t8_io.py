"""Read/write t8.json in its original layout (one question per line) so the diff shows only added fields."""
import json


def dumps(data):
    out = ["{\n"]
    lessons = list(data.items())
    for li, (lid, les) in enumerate(lessons):
        out.append(f'  {json.dumps(lid)}: {{\n')
        keys = [k for k in les if k != "questions"]
        for k in keys:
            out.append(f'    {json.dumps(k)}: {json.dumps(les[k])},\n')
        out.append('    "questions": [\n')
        qs = les["questions"]
        out.append(",\n".join("      " + json.dumps(q) for q in qs))
        out.append("\n    ]\n  }" + (",\n" if li < len(lessons) - 1 else "\n"))
    out.append("}\n")
    return "".join(out)
