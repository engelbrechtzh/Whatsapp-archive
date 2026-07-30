from pathlib import Path


class Exporter:

    def __init__(self, output_folder):
        self.output_folder = Path(output_folder)
        self.output_folder.mkdir(parents=True, exist_ok=True)

    def export_chat(self, chat_name, messages):

        filename = chat_name.replace("/", "_")
        filename = filename.replace("@", "_")
        filename = filename.replace(":", "_")

        outfile = self.output_folder / f"{filename}.txt"

        with open(outfile, "w", encoding="utf-8") as f:

            f.write("=" * 60 + "\n")
            f.write(f"Chat: {chat_name}\n")
            f.write("=" * 60 + "\n\n")

            for msg in messages:

                sender = "You" if msg["from_me"] else (msg["sender"] or "Unknown")

                f.write(msg["timestamp"] + "\n")
                f.write(sender + ":\n")
                f.write(msg["text"] + "\n\n")
                f.write("-" * 60 + "\n\n")

        return outfile
