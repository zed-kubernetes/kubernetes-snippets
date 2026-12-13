"""Cover snippet-expansion and YAML failures that can hide invalid manifests."""

import unittest

from scripts.validate_snippets import expand, load_yaml, merge_patch, unique_object


class ValidationTests(unittest.TestCase):
    """Keep escaping, mirrored defaults, and duplicate-field checks reliable."""

    def test_schema_header_and_mirrored_name_survive_expansion(self):
        """Preserve a literal schema dollar sign and linked resource names."""
        body = [
            "# yaml-language-server: \\$schema=kubernetes",
            "name: ${1:example}",
            "label: ${1:example}",
            "$0",
        ]

        rendered = expand(body)

        self.assertEqual(
            rendered,
            "# yaml-language-server: $schema=kubernetes\nname: example\nlabel: example\n",
        )

    def test_conflicting_mirrored_defaults_fail(self):
        """Reject names that appear linked but expand to different resources."""
        with self.assertRaisesRegex(ValueError, "Conflicting defaults"):
            expand(["name: ${1:frontend}", "label: ${1:backend}", "$0"])

    def test_unescaped_schema_variable_fails(self):
        """Reject a modeline that would be parsed as invalid snippet syntax."""
        with self.assertRaisesRegex(ValueError, "unescaped"):
            expand(["# yaml-language-server: $schema=kubernetes", "$0"])

    def test_duplicate_yaml_fields_fail(self):
        """Catch fragments accidentally inserted beside an existing field."""
        with self.assertRaisesRegex(ValueError, "Duplicate YAML key"):
            load_yaml("spec:\n  replicas: 1\n  replicas: 3\n")

    def test_duplicate_json_snippet_names_fail(self):
        """Prevent one snippet from silently replacing another during loading."""
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            unique_object([("Deployment", {}), ("Deployment", {})])

    def test_patch_keeps_unknown_fields_for_schema_validation(self):
        """Ensure patch validation cannot discard an invalid field before checking."""
        base = {"spec": {"replicas": 1, "selector": {"matchLabels": {"app": "example"}}}}
        patch = {"spec": {"replicas": 2, "unknownField": True}}

        merged = merge_patch(base, patch)

        self.assertEqual(merged["spec"]["replicas"], 2)
        self.assertTrue(merged["spec"]["unknownField"])
        self.assertEqual(merged["spec"]["selector"], base["spec"]["selector"])
        self.assertEqual(base["spec"]["replicas"], 1)


if __name__ == "__main__":
    unittest.main()
