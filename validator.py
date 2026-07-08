import json
import time
import yaml
import requests


def load_config(path="config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)


def load_alerts(path="sample_alerts.json"):
    with open(path, "r") as f:
        return json.load(f)


def validate_credential(domain, email, password):
    url = f"https://{domain}/api/v1/authn"
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    payload = {
        "username": email,
        "password": password,
    }

    response = requests.post(url, headers=headers, json=payload, timeout=10)

    if response.status_code == 200:
        data = response.json()
        return data.get("status", "UNKNOWN")
    elif response.status_code == 401:
        return "INVALID_CREDENTIALS"
    else:
        return f"ERROR_{response.status_code}"


def classify_result(status):
    true_positive_statuses = {
        "SUCCESS",
        "MFA_REQUIRED",
        "MFA_ENROLL",
        "PASSWORD_EXPIRED",
    }

    if status in true_positive_statuses:
        return "TRUE POSITIVE - Credential is VALID. Escalate + force password reset."
    elif status == "INVALID_CREDENTIALS":
        return "FALSE POSITIVE - Credential no longer valid. Auto-close."
    elif status == "LOCKED_OUT":
        return "INDETERMINATE - Account locked. Needs manual review."
    else:
        return f"INDETERMINATE - Unexpected status ({status}). Needs manual review."


def main():
    config = load_config()
    alerts = load_alerts()

    domain = config["okta"]["domain"]

    print(f"Processing {len(alerts)} alert(s) against Okta org: {domain}\n")

    for alert in alerts:
        email = alert["email"]
        password = alert["password"]
        emp_id = alert["employee_id"]

        print(f"--- Checking alert for {email} (Employee ID: {emp_id}) ---")

        status = validate_credential(domain, email, password)
        result = classify_result(status)

        print(f"Okta status: {status}")
        print(f"Result: {result}\n")

        time.sleep(2)


if __name__ == "__main__":
    main()