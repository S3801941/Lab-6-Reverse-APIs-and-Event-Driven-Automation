# Main application file for Lab 6 Reverse APIs and Event-Driven Automation
# Here we will setup the FastAPI app and start defining the routes and event-driven logic.
# To do that we will first import the necessary modules for the FastAPI application and logging
# Then we will define the FastAPI app instance and start adding routes and event handlers.
# The application will be set up with a shared token check for all POST endpoints and will have a centralized log(marker, **fields) function for consistent logging.
# I will also use pydantic models for request payloads if needed.
# When the server starts up it will log Server_STARTED and SECURITY_VALIDATION=TRUE or FALSE depending on if the shared token is valid or missing returning a 401 Unauthorized if invalid.
# The application will be able to do the following things:
#
# 1. returen a dad joke from https://icanhazdadjoke.com/ and send the JSON response to data/joke.json and the text to data/joke.txt
# This first request will have the log markers of WEBHOOK_RECEIVED=/joke, JOKE_API_CALLED, and RAW_SAVED=joke.json
#
# 2. Create a deck, draw 1 card, and save the card information to data/card.json and data/card.txt
# This request will have the log markers of WEBHOOK_RECEIVED=/card, CARD_API_CALLED, and RAW_SAVED=card.json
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
import logging
import json
import os

app = FastAPI()