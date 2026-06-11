# IG Decoder

Find the FHIR Implementation Guides that apply to your product — and understand what they mean for your decisions.

Built for product managers and business analysts. No FHIR expertise required.

## What it does

1. **IG Discovery** — describe your product and get a prioritized list of relevant FHIR IGs
2. **Business Decision Register** — surfaces product, UX, and data model decisions buried in technical requirements

## Stack

- Python + Streamlit
- Claude API (claude-sonnet-4-6) with prompt caching on IG content
- HL7 FHIR IG content fetched via `scripts/fetch_ig.py`

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Add your Anthropic API key
cp .env.example .env
# Edit .env and add your key

# Run the app
streamlit run app.py
```

## Pre-processing IG content

The business decision register requires IG content to be fetched first:

```bash
python scripts/fetch_ig.py us-core
python scripts/fetch_ig.py smart-on-fhir
python scripts/fetch_ig.py davinci-pas
python scripts/fetch_ig.py davinci-pdex
python scripts/fetch_ig.py bulk-fhir
```

Run once per IG. Re-run when a new version is published.

## Supported IGs

| ID | Name | Complexity |
|----|------|------------|
| us-core | US Core | M |
| smart-on-fhir | SMART on FHIR | S |
| davinci-pas | Da Vinci PAS | L |
| davinci-pdex | Da Vinci PDex | L |
| davinci-cdex | Da Vinci CDex | M |
| davinci-hrex | Da Vinci HRex | S |
| bulk-fhir | Bulk FHIR | M |
| fhir-subscriptions | FHIR Subscriptions | S |
| mcode | mCODE | L |
| ipa | IPA | M |
| carin-bb | CARIN Blue Button | M |
| ndh | NDH | L |
| sdoh-cc | SDOH Clinical Care | M |
| cds-hooks | CDS Hooks | S |
| us-drug-formulary | US Drug Formulary | M |

## Deploy to Streamlit Cloud

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repo `nikiravi04/ig-decoder`, main file `app.py`
4. Add `ANTHROPIC_API_KEY` in Secrets

---

Built by [Nikita Ravindran](https://medium.com/@ravindran.nikita)
