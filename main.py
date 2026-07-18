import yfinance as yf
import json
from InquirerPy import inquirer
import smtplib
from email.message import EmailMessage
from halo import Halo
import time
import sys

try:
    with open("config.json", "r") as f:
        config = json.load(f)
except FileNotFoundError:
    print("Error: 'config.json' not found.")
    print("Please create the 'config.json' file as described in the README.")
    sys.exit(1)
except json.JSONDecodeError:
    print("Error: 'config.json' is not a valid JSON file.")
    sys.exit(1)



def search():
    """
    Searches for a stock using the Yahoo Finance API and displays the results."""
    search_input = inquirer.text(message="Please enter the stock you want to search for: ").execute() #type: ignore
    search_result = yf.Search(search_input)

    for result in search_result.quotes:
        ticker = result.get('symbol', 'No Ticker')
        name = result.get('shortname') or result.get('longname') or 'No Name available'
        
        print(f"Ticker: {ticker} | Name: {name}")




def add():
    """
    Adds a stock to the watchlist in the config.json file.
    """
    try:
        ticker_input = inquirer.text(message="Please enter the ticker of the stock you want to add: ").execute() #type: ignore
        if not ticker_input:
            print("No ticker entered. Returning to menu.")
            return
            
        ticker_input = ticker_input.upper().strip()
        ticker = yf.Ticker(ticker_input)
        stock_history = ticker.history(period="30d")
        
        if stock_history.empty:
            raise ValueError(f"No data found for ticker '{ticker_input}'.")

        current_price = stock_history["Close"].iloc[-1]
        standard_deviation = stock_history["Close"].std()

        if standard_deviation == 0 or str(standard_deviation) == 'nan':
            standard_deviation = current_price * 0.03

        lower_threshold = current_price - (1.5 * standard_deviation)
        upper_threshold = current_price + (1.5 * standard_deviation)
        
        stock_info = ticker.info
        stock_name = stock_info.get("longName") or stock_info.get("shortName") or ticker_input
        
        new_stock = {
            "ticker": ticker_input,
            "name": stock_name,
            "lower_threshold": round(float(lower_threshold), 2),
            "upper_threshold": round(float(upper_threshold), 2)
        }
        
        config["watchlist"].append(new_stock)
        
        with open("config.json", "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
            
        print(f"\nSuccessfully added: {stock_name} ({ticker_input})")

    except ValueError as ve:
        print(f"\n[Input Error] {ve} Please check the stock symbol and try again.")
    
    except Exception as e:
        print(f"\n[Unexpected Error] An error occurred: {e}")
        print("Returning safely to the main menu.")

def send_email(subject, body, config):
    """
    Sends an email notification using the settings provided in the config dictionary.
    """
    settings = config["email_settings"]
    
    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = settings["sender_email"]
    msg['To'] = settings["receiver_email"]

    try:
        with smtplib.SMTP(settings["smtp_server"], settings["smtp_port"]) as server:
            server.starttls()
            server.login(settings["sender_email"], settings["sender_password"])
            server.send_message(msg)
            print(f"Successfully sent email notification: {subject}")
            
    except Exception as e:
        print(f"Error: Could not send email. {e}")

def server():
    """
    Starts a simple server that checks stock prices and sends email notifications if thresholds are crossed.
    """
    print("Starting the server to monitor stock prices...")
    spinner = Halo(text='Checking stock prices... Press Ctrl+C to stop.', spinner='dots')
    spinner.start()
    while True:
        for stock in config["watchlist"]:
            ticker = yf.Ticker(stock["ticker"])
            stock_history = ticker.history(period="1d")
            
            if stock_history.empty:
                print(f"No data found for ticker '{stock['ticker']}'. Skipping.")
                continue
            
            current_price = stock_history["Close"].iloc[-1]
            
            if current_price < stock["lower_threshold"]:
                subject = f"Alert: {stock['name']} ({stock['ticker']}) Price Drop"
                body = f"The price of {stock['name']} ({stock['ticker']}) has dropped below the lower threshold of {stock['lower_threshold']}. Current price: {current_price}."
                send_email(subject, body, config)
            
            elif current_price > stock["upper_threshold"]:
                subject = f"Alert: {stock['name']} ({stock['ticker']}) Price Rise"
                body = f"The price of {stock['name']} ({stock['ticker']}) has risen above the upper threshold of {stock['upper_threshold']}. Current price: {current_price}."
                send_email(subject, body, config)
        time.sleep(60)


def main():
    """
    Main function to run the stock monitoring application."""
    while True:
        start = inquirer.select( #type: ignore
            message="What would you like to do?",
            choices=[
                "Search for a stock",
                "Add a stock to watchlist",
                "Start Server",
                "Exit"
            ],
        ).execute() 

        if start == "Search for a stock":
            search()
        elif start == "Add a stock to watchlist":
            add()
        elif start == "Start Server":
            server()
        elif start == "Exit":
            print("Exiting the program.")
            break
        


if __name__ == "__main__":
    main()