"""Show the pages of hebrew-synthetic-payslips-answer-keys to your reader and see which amounts come back right.

    python3 specimeta_eval.py FOLDER           your reader: the function read_page() below
    python3 specimeta_eval.py FOLDER --demo    no reader: the right answers, with one mistake put in

FOLDER is the unpacked dataset. Python 3.9 or later, nothing else. This program opens no connection; what read_page() does is up to you."""
import json, sys
from pathlib import Path

ASK = {  # our short key: (the names in labels.json, the first one on the page counts; what your reader is asked)
    "gross": (("payslip.summary.gross_pay", "payslip.gross_pay"), "everything paid this month, before deductions"),
    "withheld": (("payslip.withheld_total",), "all deductions together"),
    "net_pay": (("payslip.net_pay",), "net pay"),
    "net_payable": (("payslip.net_payable",), "the amount paid out"),
    "id_number": (("payslip.employee.id_number",), "the employee's ID number")}

def read_page(picture, questions):
    """YOUR READER. picture: one page, the bytes of a JPEG. questions: {key: question}. Return {key: the text as printed}."""
    return {}
    # Three examples, not run by us. Each needs its own package, your key in the environment and a model name, and sends the page out.
    # import base64; b64 = base64.b64encode(picture).decode()
    # prompt = "Copy these values exactly as printed. Answer with one JSON object, same keys: " + json.dumps(questions, ensure_ascii=False)
    # Anthropic: m = anthropic.Anthropic().messages.create(model="MODEL", max_tokens=2000, messages=[{"role": "user", "content": [
    #     {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64}}, {"type": "text", "text": prompt}]}])
    #     text = "".join(b.text for b in m.content if b.type == "text")
    # OpenAI: text = openai.OpenAI().responses.create(model="MODEL", input=[{"role": "user", "content": [
    #     {"type": "input_text", "text": prompt}, {"type": "input_image", "image_url": "data:image/jpeg;base64," + b64}]}]).output_text
    # Google (from google import genai): text = genai.Client().interactions.create(model="MODEL", input=[
    #     {"type": "text", "text": prompt}, {"type": "image", "data": b64, "mime_type": "image/jpeg"}]).output_text
    # return json.loads(text[text.index("{"):text.rindex("}") + 1])

def main(folder, demo):
    sys.path.insert(0, str(folder))
    import score                                             # the dataset's own marking program: it turns a print into a value
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")             # Hebrew on any terminal

    def value_of(text, field):
        value = score.value_of(field["unit"], str(text))     # None: the text is no such value
        return value.lstrip("0") if field["unit"] == "identifier" and value else value     # a leading zero left out is no mistake

    count, mistake_owed, pages = {}, demo, 0
    for path in sorted(folder.glob("specimeta/*/labels.json")):
        labels, (layout, _, name) = json.loads(path.read_text("utf-8")), path.parent.name.partition("-")
        by_id = {f["id"]: f for f in labels["fields"]}
        answers = [f for f in labels["fields"] if f["role"] == "answer"]
        printed_label = {b: by_id[a]["text"] for a, b in labels["links"]}
        truth = {}
        for key, (names, _) in ASK.items():
            found = [f for n in names for f in answers if f["name"] == n]
            if found:
                truth[key] = found[0]
        if not truth:
            continue                                         # a page with none of these
        pages += 1
        if demo:
            got = {key: f["text"] for key, f in truth.items()}
            if mistake_owed and "net_pay" in got:
                got["net_payable"], mistake_owed = got["net_pay"], False                   # every digit right, the wrong row
        else:
            ask = {key: ASK[key][1] + (", printed: " + printed_label[f["id"]] if f["id"] in printed_label else "") for key, f in truth.items()}
            got = {k: v for k, v in (read_page((folder / "data" / layout / f"{name}.jpg").read_bytes(), ask) or {}).items() if k in ask and v}
        for key, f in truth.items():
            cell = count.setdefault(key, {}).setdefault(layout, [0, 0])
            cell[1] += 1
            if key in got and value_of(got[key], f) == value_of(f["text"], f):
                cell[0] += 1
            elif key in got:
                other = [x["name"] for x in answers if x is not f and x["unit"] == f["unit"] and value_of(got[key], x) == value_of(x["text"], x)]
                print(f"{layout} {name}  {key}: WRONG, read {got[key]}, printed {f['text']}" + (f". The page prints that as {other[0]}" if other else ""))
            else:
                print(f"{layout} {name}  {key}: left out, printed {f['text']}")
    layouts = sorted({x for row in count.values() for x in row})
    print("\n" + "right of asked".ljust(16) + "".join(x.ljust(11) for x in layouts))
    for key, row in count.items():
        print(key.ljust(16) + "".join(("%d of %d" % tuple(row[x]) if x in row else "-").ljust(11) for x in layouts).rstrip())
    right, asked = (sum(c[i] for row in count.values() for c in row.values()) for i in (0, 1))
    print(f"\n{right} of {asked} right, on {pages} pages." + (" DEMO: no reader was tested." if demo else ""))

if __name__ == "__main__":
    if len(sys.argv) < 2 or not (Path(sys.argv[1]) / "specimeta").is_dir():
        sys.exit(__doc__)
    main(Path(sys.argv[1]), "--demo" in sys.argv)
