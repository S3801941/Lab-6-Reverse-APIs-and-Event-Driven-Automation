# Main application file for Lab 6 Reverse APIs and Event-Driven Automation
# Here we will setup the FastAPI app and start defining the routes and event-driven logic.
# To do that we will first import the necessary modules for the FastAPI application and logging
# Then we will define the FastAPI app instance and start adding routes and event handlers.
# The application will be set up with a shared token check for all POST endpoints and will have a centralized log(marker, **fields) function for consistent logging.
# I will also use pydantic models for request payloads if needed.
# When the server starts up it will log Server_STARTED and SECURITY_VALIDATION=TRUE or FALSE depending on if the shared token is valid or missing returning a 401 Unauthorized if invalid.
# The application will be able to do the following things:
#

#
# 3. Connect with netwmiko to a cisco DevNet sandbox and execute a read only command, saving the output to data/device_cmd.txt, returning short json response.
# This request will have the log markers of WEBHOOK_RECEIVED=/device/command, NETWORK_DEVICE_CALLED, and CONNECT_OK: NETMIKO
#
# 4. Use RESTCONF to get system information from a network device and save the output to data/restconf_system.json and returning a JSON summary.
# This request will have the log markers of WEBHOOK_RECEIVED=/restconf/system, RESTCONF_CALLED, and RAW_SAVED=restconf_system.json
#
# 5. Use NETCONF to retrieve system/platform information from a network device and save the output to data/netconf_system.xml, parsing it to return a JSON summary.
# This request will have the log markers of WEBHOOK_RECEIVED=/netconf/system, NETCONF_CALLED, and RAW_SAVED=netconf_system.xml
#
# 6. Lastly create a webhook on the servcer to receive from the network device its running configuration that is POSTed to the server and save it to data/device_running_config.txt
# This request will have the log markers of CONFIG_BACKUP_SAVED and EEM_CONFIG_SAVED
#
# Once all of these are made I will test the endpoints to ensure they are functioning correctly and the logs are being generated as expected.
# From there I will create a data/summary.txt file to consolidate all the important information from the previous steps for an easy overview and reference.
# Once the summary is created, I will review it to ensure all key information from the previous steps is accurately captured and then log TESTING_COMPLETE.
# At that point, the lab will be considered complete and all key steps will have been documented and logged, and the log file will be ended with LAB6_END.
# Now that We know what we are doing lets get started.

from fastapi import FastAPI, Request, HTTPException
import requests
import logging
import datetime
import json
import xml.etree.ElementTree as ET
import os
import secrets

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/lab6.log"),
        logging.StreamHandler()
    ]
)

# Helper function to log messages with a marker and optional fields
def log(marker, **fields):
    message = f"{marker}"
    if fields:
        message += " - " + json.dumps(fields)
    logging.info(message)
    return message

# Initialize FastAPI application with a startup log
app = FastAPI(title="Lab 6 Reverse APIs and Event Driven Automation", description="This FastAPI application demonstrates reverse APIs and event-driven automation for network devices.", version="1.0.0")

# Configure shared token for secure communication for all POST requests
# prior to this I ran the export SHARED_TOKEN=test-token command in the terminal
SHARED_TOKEN="test-token"


# Configure startup event to log server start and security validation
@app.on_event("startup")
async def startup_event():
    log("SERVER_STARTED")
    if not SHARED_TOKEN:
        log("SECURITY_VALIDATION=FAIL")
        raise HTTPException(status_code=500, detail="Shared token generation failed")
    elif SHARED_TOKEN:
        log("SECURITY_VALIDATION=TRUE")


# Endpoint 1: /joke
# This endpoint fetches a dad joke from https://icanhazdadjoke.com/ and saves the response to data/joke.json and the text to data/joke.txt
# This first request will have the log markers of WEBHOOK_RECEIVED=/joke, JOKE_API_CALLED, and RAW_SAVED=joke.json
@app.get("/joke")
def get_joke(request: Request):
    log("WEBHOOK_RECEIVED=/joke")

    # validate security token
    token = request.headers.get("X-Webhook-Token")
    if not token or token != SHARED_TOKEN:
        log("SECURITY_VALIDATION=FAIL")
        raise HTTPException(status_code=401, detail="Invalid or missing token")
    log("SECURITY_VALIDATION=TRUE")


    # Fetch joke from external API
    response = requests.get("https://icanhazdadjoke.com/", headers={"Accept": "application/json"})
    log("JOKE_API_CALLED")


    # Check if the response is successful
    if response.status_code != 200:
        log("JOKE_FETCH=FAIL", status_code=response.status_code)
        raise HTTPException(status_code=500, detail="Failed to fetch joke")

    # Save the raw JSON response and extract the joke text
    response_json = response.json()
    joke = response_json.get("joke")
    log("RAW_SAVED=joke.json")
    with open("data/joke.json", "w") as f:
        json.dump(response_json, f)
    with open("data/joke.txt", "w") as f:
        f.write(joke)

    # Log the successful fetch of the joke
    log("JOKE_FETCH=SUCCESS")

    # Return the json response containing the joke
    return {"joke": joke}


# 2. Create a deck, draw 1 card, and save the card information to data/card.json and data/card.txt
# This request will have the log markers of WEBHOOK_RECEIVED=/card, CARD_API_CALLED, and RAW_SAVED=card.json

@app.get("/card")
def get_card(request: Request):
    log("WEBHOOK_RECEIVED=/card")

    # validate security token
    token = request.headers.get("X-Webhook-Token")
    if not token or token != SHARED_TOKEN:
        log("SECURITY_VALIDATION=FAIL")
        raise HTTPException(status_code=401, detail="Invalid or missing token")
    log("SECURITY_VALIDATION=TRUE")

    # Create a new deck and draw 1 card from the deck
    response = requests.get("https://deckofcardsapi.com/api/deck/new/draw/?count=1")
    log("CARD_API_CALLED")

    if response.status_code != 200:
        log("CARD_FETCH=FAIL", status_code=response.status_code)
        raise HTTPException(status_code=500, detail="Failed to fetch card")

    response_json = response.json()

    # Parse the first card from the response JSON to include only the card code, value, and suit.
    card = response_json.get("cards")[0]
    card = {
        "code": card.get("code"),
        "value": card.get("value"),
        "suit": card.get("suit")
    }
    with open("data/card.json", "w") as f:
        json.dump(response_json, f)
    log("RAW_SAVED=card.json")

    # Save the parsed card information to a text file formated as follows: "code: <code>, value: <value>, suit: <suit>".
    with open("data/card.txt", "w") as f:
        f.write(f"code: {card['code']}\nvalue: {card['value']}\nsuit: {card['suit']}")

    log("CARD_FETCH=SUCCESS")

    return {"card": card}
















# Configure shutdown event to log testing completion
@app.on_event("shutdown")
async def shutdown_event():
    log("TESTING_COMPLETE")