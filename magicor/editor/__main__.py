"""Start the level editor: python -m magicor.editor [level file]"""

import sys

from magicor.editor.pygame_editor import main

if __name__ == "__main__":
    sys.exit(main())
