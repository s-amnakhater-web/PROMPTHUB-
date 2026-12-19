from tests.test_setup import BaseTest

from models.variables import extract_variables


class VariableTests(BaseTest):

    # UT-10: Extract unique variables

    def test_unique_variables(self):

        text = (
            "Explain {{topic}} to a {{level}} student "
            "and give examples of {{topic}}."
        )

        result = extract_variables(text)

        self.assertEqual(
            result,
            ["topic", "level"]
        )