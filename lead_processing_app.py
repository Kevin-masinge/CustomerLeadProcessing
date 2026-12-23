from datetime import datetime

import csv
from pathlib import Path

from dataclasses import dataclass
import re


@dataclass
class Lead:
    lead_id: str
    title: str
    first_name: str
    last_name: str
    cell_phone: str
    email: str
    diary: str
    sent_to_dialer: str

    def validate(self):
        if not self.lead_id.strip():
            return False, "Missing Lead ID"

        if not self.first_name.strip():
            return False, "Missing first name"

        if not self.last_name.strip():
            return False, "Missing last name"

        if not self.cell_phone.strip():
            return False, "Missing cellphone number"

        if not re.fullmatch(r"0[0-9]{9}", self.cell_phone.strip()):
            return False, "Invalid cellphone format"

        if self.email.strip():
            email_pattern = r"[^@\s]+@[^@\s]+\.[^@\s]+"

            if not re.fullmatch(email_pattern, self.email.strip()):
                return False, "Invalid email format"

        return True, "Valid lead"

class LeadRepository:

    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def load_leads(self):

        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Input file not found: {self.file_path}"
            )

        leads = []

        with open(
            self.file_path,
            mode="r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            required_columns = [
                "LEAD_ID",
                "TITLE",
                "FIRST_NAME",
                "LAST_NAME",
                "CELL_PHONE",
                "EMAIL",
                "DIARY",
                "SENT_TO_DIALER"
            ]

            missing_columns = [
                column for column in required_columns
                if column not in (reader.fieldnames or [])
            ]

            if missing_columns:
                raise ValueError(
                    "Missing required columns: "
                    + ", ".join(missing_columns)
                )

            for row in reader:

                lead = Lead(
                    lead_id=row["LEAD_ID"],
                    title=row["TITLE"],
                    first_name=row["FIRST_NAME"],
                    last_name=row["LAST_NAME"],
                    cell_phone=row["CELL_PHONE"],
                    email=row["EMAIL"],
                    diary=row["DIARY"],
                    sent_to_dialer=row["SENT_TO_DIALER"]
                )

                leads.append(lead)

        return leads
    def save_leads(self, leads):

        temporary_file = self.file_path.with_suffix(".tmp")

        fieldnames = [
            "LEAD_ID",
            "TITLE",
            "FIRST_NAME",
            "LAST_NAME",
            "CELL_PHONE",
            "EMAIL",
            "DIARY",
            "SENT_TO_DIALER"
        ]

        try:
            with open(
                temporary_file,
                mode="w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=fieldnames
                )

                writer.writeheader()

                for lead in leads:

                    writer.writerow({
                        "LEAD_ID": lead.lead_id,
                        "TITLE": lead.title,
                        "FIRST_NAME": lead.first_name,
                        "LAST_NAME": lead.last_name,
                        "CELL_PHONE": lead.cell_phone,
                        "EMAIL": lead.email,
                        "DIARY": lead.diary,
                        "SENT_TO_DIALER": lead.sent_to_dialer
                    })

            temporary_file.replace(self.file_path)

        finally:
            if temporary_file.exists():
                temporary_file.unlink()
class LeadProcessor:

    def __init__(self):
        self.processed_ids = set()
        self.skipped_ids = []
        self.rejected_ids = []
        self.rejection_reasons = {}

    def get_eligible_leads(self, leads):

        eligible_leads = []

        for lead in leads:

            if lead.sent_to_dialer.strip().lower() == "yes":

                self.skipped_ids.append(lead.lead_id)
                continue

            valid, message = lead.validate()

            if not valid:

                self.rejected_ids.append(lead.lead_id)
                self.rejection_reasons[lead.lead_id] = message
                continue

            if lead.lead_id in self.processed_ids:

                self.rejected_ids.append(lead.lead_id)
                self.rejection_reasons[lead.lead_id] = (
                    "Duplicate Lead ID"
                )
                continue

            self.processed_ids.add(lead.lead_id)
            eligible_leads.append(lead)

        return eligible_leads
class CSVExporter:

    OUTPUT_COLUMNS = [
        "TITLE",
        "FIRST_NAME",
        "LAST_NAME",
        "CELL_PHONE",
        "EMAIL",
        "DIARY"
    ]

    def __init__(self, output_file):
        self.output_file = Path(output_file)

    def export(self, leads):


        if not leads:
            return None

        self.output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temporary_file = self.output_file.with_suffix(".tmp")

        try:
            with open(
                temporary_file,
                mode="w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=self.OUTPUT_COLUMNS
                )

                writer.writeheader()

                for lead in leads:
                    writer.writerow({
                        "TITLE": lead.title,
                        "FIRST_NAME": lead.first_name,
                        "LAST_NAME": lead.last_name,
                        "CELL_PHONE": lead.cell_phone,
                        "EMAIL": lead.email,
                        "DIARY": lead.diary
                    })

            temporary_file.replace(self.output_file)

        finally:
            if temporary_file.exists():
                temporary_file.unlink()

        return self.output_file
class ProcessingReport:

    def __init__(self, output_file):
        self.output_file = Path(output_file)

    def generate(
        self,
        total_records,
        eligible_leads,
        skipped_ids,
        rejected_ids,
        rejection_reasons
    ):

        self.output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            self.output_file,
            mode="w",
            encoding="utf-8"
        ) as file:

            file.write(
                "CUSTOMER LEAD PROCESSING SUMMARY\n"
            )

            file.write(
                "================================\n"
            )

            file.write(
                f"Run date: {datetime.now()}\n\n"
            )

            file.write(
                f"Total records: {total_records}\n"
            )

            file.write(
                f"Processed leads: {len(eligible_leads)}\n"
            )

            file.write(
                f"Previously processed: {len(skipped_ids)}\n"
            )

            file.write(
                f"Rejected leads: {len(rejected_ids)}\n\n"
            )

            file.write("PROCESSED LEAD IDS\n")

            for lead in eligible_leads:
                file.write(f"{lead.lead_id}\n")

            file.write("\nSKIPPED LEAD IDS\n")

            for lead_id in skipped_ids:
                file.write(f"{lead_id}\n")

            file.write("\nREJECTED LEAD IDS\n")

            for lead_id in rejected_ids:
                reason = rejection_reasons[lead_id]

                file.write(
                    f"{lead_id}: {reason}\n"
                )

        return self.output_file
class LeadProcessingApplication:

    def __init__(self):

        self.input_file = Path("input") / "leads.csv"

        self.output_file = (
            Path("output") / "processed_leads.csv"
        )

        self.summary_file = (
            Path("output") / "processing_summary.txt"
        )

    def run(self):

        print("CUSTOMER LEAD PROCESSING APPLICATION")
        print("------------------------------------")

        repository = LeadRepository(self.input_file)

        leads = repository.load_leads()

        processor = LeadProcessor()

        eligible_leads = processor.get_eligible_leads(leads)

        exporter = CSVExporter(self.output_file)

        generated_file = exporter.export(eligible_leads)

        if generated_file:

            for lead in eligible_leads:
                lead.sent_to_dialer = "Yes"

            repository.save_leads(leads)

        report = ProcessingReport(self.summary_file)

        generated_summary = report.generate(
            len(leads),
            eligible_leads,
            processor.skipped_ids,
            processor.rejected_ids,
            processor.rejection_reasons
        )

        print("Total records:", len(leads))
        print("Processed leads:", len(eligible_leads))
        print(
            "Previously processed:",
            len(processor.skipped_ids)
        )
        print(
            "Rejected leads:",
            len(processor.rejected_ids)
        )

        if generated_file:
            print("\nOutput file:", generated_file)

        print("Processing summary:", generated_summary)


def main():
    application = LeadProcessingApplication()

    try:
        application.run()
        return 0

    except FileNotFoundError as error:
        print("ERROR: Input file missing:", error)
        return 1

    except PermissionError as error:
        print("ERROR: Permission denied:", error)
        return 2

    except (ValueError, OSError) as error:
        print("ERROR:", error)
        return 2

    except Exception as error:
        print("UNEXPECTED ERROR:", error)
        return 3


if __name__ == "__main__":
    import sys
    sys.exit(main())