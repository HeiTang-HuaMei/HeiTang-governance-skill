from pathlib import Path


def test_readme_is_chinese_primary_and_english_is_mirror():
    zh = Path("README.md").read_text(encoding="utf-8")
    en = Path("README.en.md").read_text(encoding="utf-8")
    assert "项目定位" in zh and "快速开始" in zh
    assert "Positioning" in en and "Quick Start" in en
    assert all(term in zh for term in ["不是插件", "不是 marketplace", "不是云服务"])
    assert all(term in en for term in ["not a plugin", "not a marketplace", "not a cloud service"])
