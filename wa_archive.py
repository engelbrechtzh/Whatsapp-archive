import json
import time

from database import Database
from exporter import Exporter


def load_config():
    with open("config.json", "r") as f:
        return json.load(f)


def banner():
    print("=" * 40)
    print("        WA Archive v0.4")
    print("=" * 40)
    print()


def main():
    banner()

    print("Loading configuration...")
    config = load_config()

    db = Database(config["database"])
    exporter = Exporter(config["output"])

    print("Opening database...")

    try:
        db.connect()

        chat_count = db.get_chat_count()
        message_count = db.get_message_count()
        chats = db.get_all_chats()

        print("✓ Database opened")
        print(f"✓ Chats    : {chat_count}")
        print(f"✓ Messages : {message_count}")
        print()

        print("=" * 75)
        print("Chats")
        print("=" * 75)
        print(f"{'No':>4} {'Messages':>10}  Chat")
        print("-" * 75)

        for number, (chat_id, jid, msg_count) in enumerate(chats, start=1):
            jid = jid if jid else "<Unknown>"
            print(f"{number:>4} {msg_count:>10}  {jid}")

        print("-" * 75)
        print()
        print("0  = Exit")
        print("00 = Export ALL chats")
        print()

        choice = input("Enter chat number: ").strip()

        if choice == "0":
            db.close()
            print("Goodbye.")
            return

        # Export every chat
        if choice == "00":

            print()
            print("Exporting all chats...")
            print()

            start = time.time()

            exported = 0
            total_messages = 0

            total = len(chats)

            for index, (chat_id, chat_name, msg_count) in enumerate(chats, start=1):

                messages = db.get_chat_messages(chat_id)

                if not messages:
                    continue

                exporter.export_chat(chat_name, messages)

                exported += 1
                total_messages += len(messages)

                print(f"[{index}/{total}] {chat_name} ... OK")

            elapsed = time.time() - start

            print()
            print("=" * 40)
            print("Export Complete")
            print("=" * 40)
            print(f"Chats exported : {exported}")
            print(f"Messages       : {total_messages}")
            print(f"Time taken     : {elapsed:.2f} seconds")
            print(f"Output folder  : {config['output']}")

            db.close()
            return

        # Export one chat
        number = int(choice)

        if number < 1 or number > len(chats):
            print("Invalid selection.")
            db.close()
            return

        chat_id, chat_name, msg_count = chats[number - 1]

        print()
        print(f"Exporting {chat_name}...")
        print()

        messages = db.get_chat_messages(chat_id)

        outfile = exporter.export_chat(chat_name, messages)

        print("✓ Export complete!")
        print(f"Messages exported : {len(messages)}")
        print(f"Saved to          : {outfile}")

        db.close()

    except Exception as e:
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()