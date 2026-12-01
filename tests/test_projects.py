import importlib.machinery
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "home/dot_local/bin/executable_project-list"
loader = importlib.machinery.SourceFileLoader("projects", str(SOURCE))
spec = importlib.util.spec_from_loader(loader.name, loader)
module = importlib.util.module_from_spec(spec)
loader.exec_module(module)


class ProjectsTest(unittest.TestCase):
    def test_lists_repos_linked_worktrees_spaces_and_deduplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repos"
            repo = root / "owner" / "my project"
            repo.mkdir(parents=True)
            def git(*args):
                return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
            git("init")
            git("-c", "user.name=Test", "-c", "user.email=test@example.test", "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "initial")
            linked = root / "owner" / "linked tree"
            external = Path(temp) / "outside tree"
            git("worktree", "add", "-b", "linked", str(linked))
            git("worktree", "add", "-b", "external", str(external))
            (root / "owner" / "not a repository").mkdir()
            entries = module.projects(root)
            self.assertEqual({x["id"] for x in entries}, {str(p.resolve()) for p in [repo, linked, external]})
            self.assertEqual(len(entries), 3)
            self.assertIn("owner/my project", [x["label"] for x in entries])

    def test_absent_root_is_empty(self):
        self.assertEqual(module.projects(Path("/nonexistent-dotfiles-test-root")), [])
