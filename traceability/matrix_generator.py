import csv
import json

from traceability.jsonl_reader import read_jsonl

def build_matrix(requirements, verification_rows, waivers):
    matrix = {} #initializam un dictionar gol unde ne vom pune matricea

    for requirement in requirements: #parcurgem toate cerintele
        matrix[requirement["id"]] = {
            "verification_rows": [],
            "status": "UNCOVERED",
            "waiver_reason": ""
        } #adaugam fiecare cerinta si initial o consideram neacoperita

    seen_row_ids = set() #initializam o multime pentru identificatorii deja intalniti

    for row in verification_rows: #parcurgem toate randurile planului de verificare

        row_id = row["id"] #preluam identificatorul randului de verificare

        if row_id in seen_row_ids: #verificam daca identificatorul a mai fost intalnit
            raise ValueError(f"Duplicate verification row ID: {row_id}")

        seen_row_ids.add(row_id) #adaugam identificatorul in multime

        for spec_id in row["spec_refs"]: #parcurgem identificatorii cerintelor asociate fiecarui rand

            if spec_id not in matrix: #verificam daca cerinta exista in lista cerintelor aprobate
                raise ValueError(f"Unknown requirement reference: {spec_id}")

            matrix[spec_id]["verification_rows"].append(row["id"]) #adaugam identificatorul randului de verificare
            matrix[spec_id]["status"] = "COVERED" #marcam cerinta ca fiind acoperita

    for requirement_id, reason in waivers.items(): #parcurgem toate cerintele care au waiver

        if requirement_id not in matrix: #verificam daca cerinta asociata waiver-ului exista
            raise ValueError(f"Unknown waiver requirement: {requirement_id}")

        if not isinstance(reason, str) or not reason.strip(): #verificam daca waiver-ul are un motiv valid
            raise ValueError(f"Missing waiver reason: {requirement_id}")

        matrix[requirement_id]["status"] = "WAIVED" #marcam cerinta ca fiind exceptata
        matrix[requirement_id]["waiver_reason"] = reason #salvam motivul pentru care cerinta este exceptata

    for row in verification_rows: #parcurgem toate randurile planului de verificare
        for spec_id in row["spec_refs"]: #parcurgem cerintele asociate fiecarui rand
            expected_waiver = waivers.get(spec_id) #preluam waiver-ul aprobat pentru cerinta
            actual_waiver = row.get("waiver") #preluam waiver-ul din planul de verificare

            if expected_waiver != actual_waiver: #verificam daca cele doua waiver-uri coincid
                raise ValueError(f"Waiver mismatch: {spec_id}")

    return matrix



def export_matrix_csv(matrix, output_path):
    with open(output_path, "w", encoding="utf-8", newline="") as file: #deschidem fisierul
        writer = csv.writer(file) #cream un obiect care permite scrierea datelor in format csv

        writer.writerow(["requirement_id", "verification_rows", "status", "waiver_reason"]) #scriem antetul tabelului

        for requirement_id, data in matrix.items(): #parcurgem fiecare element al dictionarului
            writer.writerow([
                requirement_id,
                "; ".join(data["verification_rows"]),
                data["status"],
                data["waiver_reason"]
            ]) #scriem pe fiecare rand identificatorul cerintei, randurile asociate, statusul si motivul waiver-ului


def generate_matrix(spec_path, vplan_path, waivers_path, output_path):
    requirements = read_jsonl(spec_path) #citim cerintele hardware din fisierul jsonl
    verification_rows = read_jsonl(vplan_path) #citim randurile planului de verificare

    with open(waivers_path, "r", encoding="utf-8") as file: #deschidem fisierul cu waiver-uri
        waivers = json.load(file) #citim waiver-urile din fisierul json

    matrix = build_matrix(requirements, verification_rows, waivers) #construim matricea de trasabilitate

    export_matrix_csv(matrix, output_path) #salvam matricea in fisierul csv

    return matrix

