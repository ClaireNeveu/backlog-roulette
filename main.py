from dataclasses import dataclass
import argparse
import os.path
import random

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

# The ID and range of a sample spreadsheet.
SPREADSHEET_ID = "1JjGWIfJPPE0PcpNwDbKLwwVrb0zKZp3RM1l_N5cJM9Q"
RANGE = "The Backlog!A2:F"
SHOW_LENGTH = 150


@dataclass
class Film:
    title: str
    year: int
    length: int
    owner: str
    download: str | None
    christmas: bool

def clean_name(name: str) -> str:
    return name.replace("'", "").replace(" ", "").lower()


def format_film(film: Film) -> str:
    return f"{film.title} - {film.year} - {film.length} - {film.owner}"


def main():
    parser = argparse.ArgumentParser(prog="Backlog Roulette")
    parser.add_argument("participants", nargs="*", help="Participants in the showing")
    parser.add_argument("--reserve", nargs="*", help="Participants who should only be chosen as a fallback")
    parser.add_argument("--christmas", action=argparse.BooleanOptionalAction, help="Only select winter holiday films")
    
    args = parser.parse_args()
    participants = args.participants
    reserve_participants = args.reserve or []
    print("Selecting from the backlogs of:")
    print(", ".join(participants), "\n")

    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    try:
        service = build("sheets", "v4", credentials=creds)

        # Call the Sheets API
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE).execute()
        films = []
        reserve_films = []
        for row in result.get("values", []):
            owner = clean_name(row[3])
            if owner in participants:
                films.append(
                    Film(
                        title=row[0],
                        year=int(row[1]),
                        length=int(row[2]),
                        owner=clean_name(row[3]),
                        download=row[4] if len(row) >= 5 else None,
                        christmas=(row[5] == "X") if len(row) >= 6 else False,
                    )
                )
            if owner in reserve_participants:
                reserve_films.append(
                    Film(
                        title=row[0],
                        year=int(row[1]),
                        length=int(row[2]),
                        owner=clean_name(row[3]),
                        download=row[4] if len(row) >= 5 else None,
                        christmas=(row[5] == "X") if len(row) >= 6 else False,
                    )
                )

        if args.christmas:
            films = [f for f in films if f.christmas]
        random.shuffle(films)

        first_film = films[0]
        del films[0]
        remaining_time = 150 - first_film.length - 5
        if remaining_time <= 0:
            print("Single Feature")
            print(format_film(first_film))
            return

        eligible_films = [
            f
            for f in films
            if f.length <= remaining_time
            and f.length >= (remaining_time - 30)
            and f.owner != first_film.owner
        ]

        if len(eligible_films) == 0 and len(reserve_films) > 0:
            eligible_films = [
                f
                for f in reserve_films
                if f.length <= remaining_time
                and f.length >= (remaining_time - 30)
                and f.owner != first_film.owner
            ]

        if len(eligible_films) == 0:
            print("Single Feature (No Matching films)")
            print(format_film(first_film))
            return

        random.shuffle(eligible_films)

        print("Double Feature")
        print("------------------")
        print(format_film(first_film))
        print(format_film(eligible_films[0]))
        print("\nDownload From")
        print(first_film.download)
        print(eligible_films[0].download)
    except HttpError as err:
        print(err)


if __name__ == "__main__":
    main()
