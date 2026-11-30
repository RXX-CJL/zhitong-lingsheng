# -*- coding: utf-8 -*-
"""出处守卫：severity 是自定映射，不许对外宣称有权威出处。

为什么单独写这个测试（2026-11-08）：
    D1 那次教训是「底分与系数都不是变量」——我这轮差点重犯：
    severity 映射是我自己编的，注释却写成「依据行为本身对人的危害」，
    读代码的人会以为它有交规或项目出处。
    这类错误不会被功能测试抓到（值是对的，出处是假的），
    所以单独写一条断言把「出处声明」本身钉死。

运行：
    cd E:/output/1/api && python -m pytest tests/test_severity_provenance.py -v
"""
import os
import re
import sys

import pytest

_API_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_REPO_ROOT = os.path.dirname(_API_DIR)
sys.path.insert(0, _API_DIR)

SRC = os.path.join(_API_DIR, 'event_explainer.py')
SCHEMA = os.path.join(_REPO_ROOT, 'docs', 'EVENT_EXPLAINER_SCHEMA.md')


def _read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


# ======================================================================
# 1. 源码里必须带出处声明，且必须写明「项目没有既有口径」
# ======================================================================
def test_source_declares_self_defined_provenance():
    src = _read(SRC)
    assert '出处声明' in src, '源码缺「出处声明」区块'
    assert '本项目**没有**既有的严重度口径' in src
    # 必须点出查证过的三个落点
    for probe in ('BEHAVIOR_RULES.md', 'models.py', 'grep'):
        assert probe in src, f'出处声明里没写查过 {probe}'
    # 必须写明会让位
    assert '以他们为准' in src
    # 必须写清自定阈值的两个值都是自定的
    assert '1.5 为自定' in src or '1.5' in src


# ======================================================================
# 2. 不许出现「假装有出处」的措辞
# ======================================================================
FORBIDDEN = [
    '依据行为本身对人的危害',   # 原文，听起来像权威依据
    '依据交规',
    '标准规定',
    '按国标',
    '根据规范',
]


@pytest.mark.parametrize('word', FORBIDDEN)
def test_source_has_no_fake_authority_phrasing(word):
    src = _read(SRC)
    assert word not in src, f'源码出现可能的伪出处措辞: {word}'


# ======================================================================
# 3. schema 文档同步（改一处不改另一处 = 文档漂移）
# ======================================================================
def test_schema_doc_has_same_provenance():
    doc = _read(SCHEMA)
    assert '出处声明' in doc, 'schema 文档缺出处声明'
    assert '本项目没有既有的严重度口径' in doc
    # 三条查证证据都要在
    assert 'BEHAVIOR_RULES.md' in doc
    assert 'models.py' in doc
    assert '零命中' in doc
    # 1.5 必须标明是自定
    assert '1.5 这个阈值是自定的' in doc


# ======================================================================
# 4. 代码与文档的映射必须一致（防两处各改一半）
# ======================================================================
def test_code_and_doc_mapping_match():
    from event_explainer import _SEVERITY_BY_TYPE

    doc = _read(SCHEMA)
    # 从文档表格里抠出「行为 | 基础严重度」
    pairs = re.findall(r'\|\s*`?(\w+)`?\s+[\u4e00-\u9fa5]+\s*\|\s*([低中高])\s*\|', doc)
    doc_map = dict(pairs)

    assert len(doc_map) == 8, f'文档表格解析出 {len(doc_map)} 行，应为 8'
    assert doc_map == _SEVERITY_BY_TYPE, (
        f'代码与文档映射不一致\n代码: {_SEVERITY_BY_TYPE}\n文档: {doc_map}'
    )


# ======================================================================
# 5. 自定映射不等于乱定：排序逻辑必须站得住
# ======================================================================
def test_severity_covers_all_behaviors_with_valid_values():
    from event_explainer import BEHAVIOR_TYPE_CN, _SEVERITY_BY_TYPE

    assert set(_SEVERITY_BY_TYPE) == set(BEHAVIOR_TYPE_CN), 'severity 未覆盖全部 8 类'
    assert all(v in ('低', '中', '高') for v in _SEVERITY_BY_TYPE.values())

    # 排序逻辑自检：涉及行人的一定 ≥ 中
    assert _SEVERITY_BY_TYPE['pedestrian_crossing'] in ('中', '高')
    # 纯秩序问题（违停）不能定成高——否则「自定」就变成了随便定
    assert _SEVERITY_BY_TYPE['illegal_parking'] == '低'
