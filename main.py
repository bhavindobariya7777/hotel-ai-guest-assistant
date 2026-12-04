"""Convenient terminal entry point for the hotel guest assistant."""
from app.assistant import create_state, process_message

def main():
    print("Sunrise Hotel assistant demo. Type 'exit' to quit.")
    state = create_state()
    while True:
        message = input("Guest: ").strip()
        if message.lower() in {"exit", "quit"}:
            break
        try:
            state = process_message(message, state)
            print("Assistant:", state.get("response", ""))
            if state.get("booking_lead"):
                print("DEMO booking lead:", state["booking_lead"])
            if state.get("service_request"):
                print("DEMO service request:", state["service_request"])
        except Exception as exc:
            print("Assistant setup error:", exc)

if __name__ == "__main__":
    main()
