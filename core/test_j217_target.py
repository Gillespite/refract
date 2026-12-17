"""J217（iPad Air 3）macOS 12.6 WIP：目标可以加载，但还没接入系统补丁。不需要设备。"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

from core import target

REPO = Path(__file__).resolve().parent.parent


class J217TargetTests(unittest.TestCase):
    def test_device_identity(self):
        d = target.device("j217")
        self.assertEqual((d["product"], d["model"], d["soc"]), ("iPad11,3", "j217ap", "t8020"))
        self.assertEqual(d["native"]["build"], "19H12")
        self.assertEqual(d["native"]["ipsw"], "iPad_Spring_2019_15.7_19H12_Restore.ipsw")

    def test_port_is_wip_scaffold(self):
        port = target.ports("j217")["macos12"]
        self.assertEqual(port["features"], [])
        self.assertEqual(port["patch_groups"], ["device/t8020/macos12"])
        self.assertIn("j217_kernel", port["derived"])

    def test_cli_lists_only_bases(self):
        env = dict(os.environ, REFRACT_DEVICE="j217")
        proc = subprocess.run([sys.executable, str(REPO / "refract.py"), "--device", "j217",
                               "list", "--target", "j217-macos12"],
                              cwd=str(REPO), env=env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("dt.base", proc.stdout)
        self.assertIn("kc.j217_clean", proc.stdout)
        self.assertIn("features=[]", proc.stdout + proc.stderr)   # log 走 stderr


if __name__ == "__main__":
    unittest.main()
