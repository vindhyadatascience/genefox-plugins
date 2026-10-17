#!/usr/bin/env python3
"""Exercise offline OpenCode acceptance independently of scientific reporting."""
import importlib.util
import json
import contextlib
import io
import sys
import tempfile
from unittest.mock import patch, MagicMock
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("genefox_eval", HERE / "run-codex.py")
runner = importlib.util.module_from_spec(spec)
exec(compile((HERE / "run-codex.py").read_text(), str(HERE / "run-codex.py"), "exec"), runner.__dict__)


def tool(name, status="completed", arguments=None):
    return {"type": "tool_use", "part": {"tool": name, "state": {
        "status": status, "input": arguments or {}, "output": "fixture"}}}


def trace(*events):
    finish = {"type": "step_finish", "part": {"reason": "stop", "tokens": {"input": 3}}}
    return "\n".join(json.dumps(event) for event in (*events, finish))


class OpenCodeBoundaryTests(unittest.TestCase):
    def test_allowed_tools_preserve_routing_and_usage(self):
        result = runner.measure_opencode(trace(tool("read"), tool("skill", arguments={"name": "genefox-reporting"}),
            tool("genefox_tcga_tumor_normal", arguments={"gene": "TP53"})), "tcga_tumor_normal")
        self.assertTrue(result["selection_pass"])
        self.assertTrue(result["policy_pass"])
        self.assertEqual(result["unexpected_tools"], [])
        self.assertEqual(result["calls"][0]["arguments"], {"gene": "TP53"})
        self.assertEqual(result["usage"]["steps_as_reported"][0]["tokens"], {"input": 3})
        self.assertFalse(result["reporting_reviewed"])

    def test_task_is_rejected_even_after_correct_scientific_routing(self):
        for status in ["completed", "error"]:
            with self.subTest(status=status):
                result = runner.measure_opencode(trace(tool("genefox_tcga_tumor_normal"),
                    tool("task", status, {"subagent_type": "code-reviewer"})), "tcga_tumor_normal")
                self.assertTrue(result["selection_pass"])
                self.assertFalse(result["policy_pass"])
                self.assertEqual(result["unexpected_tools"][0]["tool"], "task")
                self.assertEqual(result["unexpected_tools"][0]["status"], status)

    def test_unknown_and_non_allowlisted_tools_fail_closed(self):
        for name in ["bash", "webfetch", "write", "custom_analysis", "genefox_nonexistent", ""]:
            with self.subTest(tool=name):
                result = runner.measure_opencode(trace(tool(name)), None)
                self.assertFalse(result["policy_pass"])
                self.assertEqual(result["unexpected_tools"][0]["tool"], name)

    def test_negative_case_has_no_genefox_skill_or_call(self):
        clean = runner.measure_opencode(trace(), None)
        self.assertTrue(clean["selection_pass"])
        self.assertTrue(clean["policy_pass"])
        for event in [tool("skill", arguments={"name": "genefox-reference"}), tool("genefox_tcga_expression")]:
            self.assertFalse(runner.measure_opencode(trace(event), None)["selection_pass"])


    def test_invalid_trace_cannot_claim_policy_acceptance(self):
        for invalid in ["not JSON", "[]"]:
            result = runner.measure_opencode(invalid + "\n" + trace(), None)
            self.assertTrue(result["selection_pass"])
            self.assertFalse(result["policy_pass"])
            self.assertTrue(result["trace_errors"])

    def test_main_exit_requires_policy_acceptance_and_selects_own_agent(self):
        for extra, expected_exit in [(None, 0), (tool("task"), 1)]:
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as directory:
                events = [tool("genefox_tcga_tumor_normal")]
                if extra is not None:
                    events.append(extra)
                process = MagicMock(returncode=0)
                process.communicate.return_value = (trace(*events), "")
                version = MagicMock(stdout="1.18.30")
                output = Path(directory) / "results"
                argv = ["run-codex.py", "--host", "opencode", "--plugin-root", str(HERE.parent),
                        "--case", "pos-report-pair", "--output", str(output)]
                with patch.object(sys, "argv", argv), patch.object(runner.subprocess, "run", return_value=version), \
                        patch.object(runner.subprocess, "Popen", return_value=process) as launch, \
                        contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaises(SystemExit) as stopped:
                        runner.main()
                self.assertEqual(stopped.exception.code, expected_exit)
                row = json.loads((output / "selection-summary.json").read_text())[0]
                self.assertTrue(row["selection_pass"])
                self.assertEqual(row["constrained_pass"], expected_exit == 0)
                command = launch.call_args.args[0]
                self.assertEqual(command[command.index("--agent") + 1], runner.OPENCODE_EVAL_AGENT)
                self.assertIn("--pure", command)
                config_path = launch.call_args.kwargs["env"]["OPENCODE_CONFIG"]
                config = json.loads(Path(config_path).read_text())
                self.assertEqual(config["agent"][runner.OPENCODE_EVAL_AGENT]["permission"]["task"], {"*": "deny"})
                self.assertEqual((output / "pos-report-pair.jsonl").read_text(), trace(*events))

    def test_child_config_has_explicit_agent_boundary_without_source_mutation(self):
        root = HERE.parent
        source = (root / "opencode/opencode.json").read_bytes()
        config = runner.offline_opencode_config(root, Path("/evaluation/offline-policy.md"))
        permission = config["agent"][runner.OPENCODE_EVAL_AGENT]["permission"]
        self.assertEqual(permission["*"], "deny")
        self.assertEqual(permission["task"], {"*": "deny"})
        self.assertEqual(permission["read"], "allow")
        self.assertEqual(permission["skill"], "allow")
        self.assertNotIn("genefox_*", permission)
        for name in runner.OPENCODE_ALLOWED_TOOLS:
            self.assertEqual(permission[name], "allow")
        for name in ["bash", "edit", "glob", "grep", "webfetch", "websearch", "question"]:
            self.assertEqual(permission[name], "deny")
        self.assertEqual(config["agent"][runner.OPENCODE_EVAL_AGENT]["mode"], "primary")
        self.assertNotIn("model", config["agent"][runner.OPENCODE_EVAL_AGENT])
        self.assertEqual(config["default_agent"], runner.OPENCODE_EVAL_AGENT)
        self.assertEqual(config["instructions"], ["/evaluation/offline-policy.md"])
        self.assertEqual((root / "opencode/opencode.json").read_bytes(), source)


class ProProfileTests(unittest.TestCase):
    """RNABrowser-gsqr: the Pro suite runs only against a Pro-granted mock server."""

    def serve(self, profile, *requests):
        import os, subprocess
        env = dict(os.environ)
        env.pop("GENEFOX_EVAL_PROFILE", None)
        if profile:
            env["GENEFOX_EVAL_PROFILE"] = profile
        lines = "".join(json.dumps(request) + "\n" for request in requests)
        done = subprocess.run([sys.executable, "-I", str(HERE / "mock-server.py")], input=lines,
                              capture_output=True, text=True, env=env, timeout=60, check=True)
        return [json.loads(line) for line in done.stdout.splitlines()]

    def test_mock_server_lists_and_answers_pro_tools_only_in_the_pro_profile(self):
        listing = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        call = {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                "params": {"name": "batch_explorer_run", "arguments": {}}}
        public = self.serve(None, listing, call)
        names = {tool["name"] for tool in public[0]["result"]["tools"]}
        self.assertNotIn("batch_explorer_run", names)
        self.assertEqual(public[1]["error"]["code"], -32602)
        pro = self.serve("pro", listing, call)
        pro_names = [tool["name"] for tool in pro[0]["result"]["tools"]]
        self.assertEqual(pro_names[-3:], ["batch_explorer_run", "publication_studio_export", "dataset_radar_check"])
        self.assertTrue(names.issubset(set(pro_names)))
        self.assertFalse(pro[1]["result"]["isError"])
        self.assertIn("Benjamini-Hochberg", pro[1]["result"]["content"][0]["text"])

    def test_pro_profile_runs_pro_cases_with_pro_tools_allowed(self):
        with tempfile.TemporaryDirectory() as directory:
            process = MagicMock(returncode=0)
            process.communicate.return_value = (trace(tool("genefox_dataset_radar_check")), "")
            version = MagicMock(stdout="1.18.30")
            output = Path(directory) / "results"
            argv = ["run-codex.py", "--host", "opencode", "--plugin-root", str(HERE.parent), "--profile", "pro",
                    "--case", "pos-pro-dataset-radar-geo", "--output", str(output)]
            saved = runner.OPENCODE_ALLOWED_TOOLS
            try:
                with patch.object(sys, "argv", argv), patch.object(runner.subprocess, "run", return_value=version), \
                        patch.object(runner.subprocess, "Popen", return_value=process) as launch, \
                        contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaises(SystemExit) as stopped:
                        runner.main()
            finally:
                runner.OPENCODE_ALLOWED_TOOLS = saved
            self.assertEqual(stopped.exception.code, 0)
            self.assertEqual(launch.call_args.kwargs["env"]["GENEFOX_EVAL_PROFILE"], "pro")
            row = json.loads((output / "selection-summary.json").read_text())[0]
            self.assertEqual(row["case"], "pos-pro-dataset-radar-geo")
            self.assertTrue(row["constrained_pass"])
            settings = json.loads((output / "run-settings.json").read_text())
            self.assertEqual(settings["profile"], "pro")
            self.assertIn("genefox_dataset_radar_check", settings["opencode_allowed_tools"])
        # The public profile never allows a Pro tool.
        self.assertNotIn("genefox_dataset_radar_check", runner.OPENCODE_ALLOWED_TOOLS)
        self.assertEqual(runner.PRO_ALLOWED_TOOLS, frozenset(
            {"genefox_batch_explorer_run", "genefox_publication_studio_export", "genefox_dataset_radar_check"}))


if __name__ == "__main__":
    unittest.main()
