import csv
import json

from traceability.jsonl_reader import read_jsonl
from traceability.matrix_generator import build_matrix


def find_uncovered_requirements(matrix):
    uncovered = [] #initializam o lista unde vom salva identificatorii cerintelor neacoperite

    for requirement_id, data in matrix.items(): #parcurgem fiecare element al dictionarului
        if data["status"] == "UNCOVERED": #verificam daca cerinta este neacoperita
            uncovered.append(requirement_id) #adaugam cerinta in lista de cerinte neacoperite

    return uncovered


def export_uncovered_csv(uncovered, output_path):
    with open(output_path, "w", encoding="utf-8", newline="") as file: #deschidem fisierul
        writer = csv.writer(file) #cream un obiect care permite scrierea datelor in format csv

        writer.writerow(["requirement_id"]) #scriem antetul fisierului csv

        for requirement_id in uncovered: #parcurgem lista cerintelor neacoperite
            writer.writerow([requirement_id]) #scriem fiecare identificator pe un rand separat



def generate_uncovered_report(spec_path, vplan_path, waivers_path, output_path):
    requirements = read_jsonl(spec_path) #citim cerintele hardware
    verification_rows = read_jsonl(vplan_path) #citim randurile planului de verificare

    with open(waivers_path, "r", encoding="utf-8") as file: #deschidem fisierul cu waiver-uri
        waivers = json.load(file) #citim waiver-urile aprobate

    matrix = build_matrix(requirements, verification_rows, waivers) #construim matricea de trasabilitate

    uncovered = find_uncovered_requirements(matrix) #identificam cerintele cu statusul UNCOVERED

    export_uncovered_csv(uncovered, output_path) #exportam rezultatul intr-un fisier csv

    return uncovered
