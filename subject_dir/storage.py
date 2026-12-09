import csv
import gzip

from django.core.files.storage import storages


def read_csv_gz(storage_name, path):
    storage = storages[storage_name]
    with storage.open(path, "rb") as f:
        with gzip.open(f, mode="rt", encoding="utf-8-sig", newline="") as text:
            return list(csv.DictReader(text))


def get_subjects_from_storage():
    storage_name = "azure_subjects"
    subject_file_name = "english-and-welsh-subject-names.csv.gz"
    subjects_file = read_csv_gz(storage_name, subject_file_name)
    return subjects_file
