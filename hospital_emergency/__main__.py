"""``python -m hospital_emergency`` opens the desktop app; add ``--cli`` for the text menu."""

import sys


def run() -> None:
    if "--cli" in sys.argv[1:]:
        from hospital_emergency.main import main
    else:
        from hospital_emergency.gui import main
    main()


if __name__ == "__main__":
    run()
