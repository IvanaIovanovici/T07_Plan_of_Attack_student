import csv

from traceability.jsonl_reader import read_jsonl


def build_matrix(requirements, verification_rows):
    matrix = {} #initializam un dictionar gol unde ne vom pune matricea

    for requirement in requirements: #parcurgem toate cerintele
        matrix[requirement["id"]] = [] #adaugam identificatorul fiecarei cerinte caruia initial ii asociem o lista goala 

    for row in verification_rows: #parcurgem toate randurile planului de verificare
        for spec_id in row["spec_refs"]: #parcurgem identificatorii cerintelor asociate fiecarui rand
            if spec_id in matrix: #daca cerinta exista in lista cerintelor aprobate
                matrix[spec_id].append(row["id"]) #adaugam identificatorul randului de verificare in lista cerintei

    return matrix


def export_matrix_csv(matrix, output_path):
    with open(output_path, "w", encoding="utf-8", newline="") as file: #deschidem fisierul
        writer = csv.writer(file) #cream un obiect care permite scrierea datelor in format csv

        writer.writerow(["requirement_id", "verification_rows"]) #scriem antetul tabelului

        for requirement_id, row_ids in matrix.items(): #parcurgem dictionarul 
            writer.writerow([requirement_id, "; ".join(row_ids)]) #transformam lista intr-un sir de caractere separat prin ";"


def generate_matrix(spec_path, vplan_path, output_path):
    requirements = read_jsonl(spec_path) #citim cerintele hardware din fisierul json
    verification_rows = read_jsonl(vplan_path) #citim randurile planului de verificare

    matrix = build_matrix(requirements, verification_rows) #construim matricea de trasabilitate

    export_matrix_csv(matrix, output_path) #salvam matricea in fisierul csv

    return matrix
