"""Whitelist for `vulture tests vulture_whitelist_tests.py`.

vulture only parses this file, it does not run it. It lists names that vulture
reports in tests/ although unittest.mock or pytest use them at run time. The
analysis of every report is in REPORT.md (vulture section, tests/).
"""

from unittest.mock import NonCallableMock

# `stub.return_value = ...` and `stub.side_effect = [...]` configure the answers
# of create_autospec stubs; unittest.mock reads them when the stub is called.
NonCallableMock.return_value
NonCallableMock.side_effect

# Autouse fixture TestServerClientSystem.server_for_tests: pytest finds it by
# the decorator and calls it itself, no test refers to it by name.
_.server_for_tests
