import json


def read_jsonl(file_path): 
    records = [] #cream o lista unde stocam inregistrarile citite din fisier

    with open(file_path, "r", encoding="utf-8") as file: #deschidem fisierul
        for line_number, line in enumerate(file, start=1): #parcurgem fisierul linie cu linie
            line = line.strip() #eliminam spatiile

            if not line: #ignoram liniile goale
                continue

            try:
                record = json.loads(line) #transformam sirul JSON intr-un obiect Python
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON in {file_path}, line {line_number}"
                ) from error

            if not isinstance(record, dict): #verificam tipul inregistrarii
                raise ValueError(
                    f"Expected a JSON object in {file_path}, "
                    f"line {line_number}"
                )

            records.append(record) #adaugam inregistrarea in lista
            
    return records