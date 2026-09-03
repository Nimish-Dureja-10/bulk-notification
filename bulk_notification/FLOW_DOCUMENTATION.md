# Bulk Notification Service Flow Documentation

This document explains the complete execution flow of the bulk-notification sending service, describing how each component interacts step-by-step.

---

## High-Level Execution Flow

```mermaid
flowchart TD
    Start([Start Program]) --> InitConfig["Load config.py / Initialize cosmos_client.py"]
    InitConfig --> CallMain["Execute main()"]
    CallMain --> PromptCountry["Prompt User for Country (optional, e.g. ET, TZ)"]
    PromptCountry --> PromptLimit["Prompt User for Limit (optional)"]
    PromptLimit --> Fetch["Call fetch_users(country, limit)"]
    Fetch --> SaveJSON["Save to fetched_users.json"]
    SaveJSON --> Split["Call split_users()"]
    Split --> InputSubject["Prompt User for Email Subject"]
    InputSubject --> InputEmailBody["Prompt User for Email Body"]
    InputEmailBody --> InputWABody["Prompt User for WhatsApp Message"]
    InputWABody --> PromptConfirm{"Prompt 'Send? (y/n)'"}
    
    PromptConfirm -- "No (not 'y')" --> Exit([Exit Program])
    
    PromptConfirm -- "Yes ('y')" --> LoopEmail["Loop email batches using chunks()"]
    LoopEmail --> SendEmail["Call send_email() for each user"]
    SendEmail --> LogEmail["Call log() to success.log / failed.log"]
    LogEmail --> LoopEmail
    
    LoopEmail -- "Emails Done" --> LoopWA["Loop phone batches using chunks()"]
    LoopWA --> SendWA["Call send_whatsapp() for each user"]
    SendWA --> LogWA["Call log() to success.log / failed.log"]
    LogWA --> LoopWA
    
    LoopWA -- "WhatsApp Done" --> End([Print 'Done.' and Exit])
```

---

## Detailed Step-by-Step Walkthrough

### 1. Initialization and Configuration Setup
* The script execution starts at the main entry point in [main.py](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/main.py#L39-L40), which triggers the [main()](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/main.py#L9-L38) function.
* During the module imports:
  * [config.py](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/config.py) runs `load_dotenv()` to read env variables (`COSMOS_ENDPOINT`, `MAILGUN_API_KEY`, etc.).
  * [cosmos_client.py](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/cosmos_client.py#L5-L6) initializes the `CosmosClient` and configures the database and container client instances.

### 2. Fetching User Records
* [main()](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/main.py#L9) prompts the user for:
  1. An optional country code (e.g., `ET`, `TZ`, `IN`).
  2. An optional fetch limit.
* It then invokes [fetch_users(country, limit)](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/user_service.py#L7-L15).
* [fetch_users(country, limit)](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/user_service.py#L7-L15) dynamically selects which Cosmos DB container client to query:
  * If `country` is `IN` (India), it routes to `container_india` (`https://sdaprofile-india.documents.azure.com:443/`).
  * Otherwise, it routes to the global `container` (`https://sdaprofile.documents.azure.com:443/`).
* The function queries the selected container to return items of type `appusers` that have `profileEmail` defined. If `country` is provided, it filters by the country code (`c.country = @country`). If a limit is specified, it prepends `TOP {limit}` to the select query. SQL aliases project `profileName` as `name` and `profileEmail` as `email`.
* Once fetched, the list of users is serialized and saved to `fetched_users.json` in the workspace directory for inspection and verification.

### 3. Contact Classification (Email vs. WhatsApp)
* [main()](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/main.py#L11) invokes [split_users(users)](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/user_service.py#L11-L19).
* Inside [split_users()](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/user_service.py#L11-L19):
  * The method iterates through the user list.
  * It tests the `email` value against `EMAIL` and `PHONE` regular expressions.
  * If the string matches the email pattern, it is added to the `emails` list.
  * If it matches the phone pattern, it is added to the `phones` list.
* The script then prints the counts of total users, emails, and phone recipients to console.

### 4. Input Collection and Confirmation
* The operator is prompted to provide input:
  1. **Email Subject**: Entered as a single line.
  2. **Email Body**: Multiple lines can be entered. Typing a blank line finishes input.
  3. **WhatsApp Message**: Multiple lines can be entered. Typing a blank line finishes input.
* The console asks `Send? (y/n): `. If input is anything other than `y` (case-insensitive), program execution terminates immediately.

### 5. Email Notification Loop
* If confirmed, the program iterates through the `emails` list:
  * It divides the array into segments of size `EMAIL_BATCH_SIZE` via the [chunks()](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/utils.py#L2-L4) helper.
  * For each recipient in each batch, it calls [send_email(to, subject, body)](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/sender.py#L5-L13).
    * If `DRY_RUN` config is enabled, it returns `True, "DRY_RUN"`.
    * Otherwise, it pushes the request to the Mailgun messages API endpoint.
  * The result is recorded using the custom [log()](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/logger.py#L5-L7) method:
    * Successful requests are appended to `logs/success.log`.
    * Failed requests are appended to `logs/failed.log`.

### 6. WhatsApp Notification Loop
* Once the emails are sent, the program handles the `phones` list:
  * It divides the array into segments of size `WHATSAPP_BATCH_SIZE` via the [chunks()](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/utils.py#L2-L4) helper.
  * For each recipient in each batch, it calls [send_whatsapp(phone, message)](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/sender.py#L15-L20).
    * If `DRY_RUN` config is enabled, it returns `True, "DRY_RUN"`.
    * Otherwise, it makes an HTTP POST request to the configured `TURN_BASE_URL` with the WhatsApp text payload.
  * The outcome is recorded using [log()](file:///c:/Users/afids/Downloads/bulk_notification/bulk_notification/logger.py#L5-L7) to `logs/success.log` or `logs/failed.log`.

### 7. Completion
* After completing both loops, the script prints `Done.` on the console and exits.
