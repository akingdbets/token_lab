"""Exact dotted-property witnesses from fenced YAML mappings.

This does not normalize names or infer paths from text. Only a complete path
through mapping keys to a scalar leaf qualifies. Unsupported/ambiguous YAML
(aliases, tags, duplicate keys/flattened paths, complex keys, sequences) fails
closed. Markdown frontmatter, prose, JSON and separate blocks never combine.
"""
from functools import lru_cache
import re
import yaml
from yaml.nodes import MappingNode, ScalarNode
from yaml.tokens import AliasToken, AnchorToken, DirectiveToken, TagToken

_SEGMENT = re.compile(r'[A-Za-z_][A-Za-z0-9_-]*(?:\.[A-Za-z_][A-Za-z0-9_-]*)*\Z')
_DOTTED = re.compile(r'[A-Za-z_][A-Za-z0-9_-]*(?:\.[A-Za-z_][A-Za-z0-9_-]*)+\Z')


def yaml_blocks(markdown):
    """Yield (body, first body line) for complete YAML fences only."""
    opening = None
    lines = []
    start = 0
    for number, line in enumerate(markdown.splitlines(), 1):
        if opening is None:
            m = re.match(r'^ {0,3}(`{3,}|~{3,})([^\r\n]*)$', line)
            if m:
                fence, info = m.groups()
                opening = (fence[0], len(fence), info.strip().lower() in ('yaml', 'yml'))
                lines = []
                start = number + 1
        else:
            char, size, eligible = opening
            if re.fullmatch(r' {0,3}' + re.escape(char) + '{' + str(size) + r',}[ \t]*', line):
                if eligible:
                    yield '\n'.join(lines), start
                opening = None
            else:
                lines.append(line)


@lru_cache(maxsize=256)
def yaml_property_witnesses(markdown):
    """Return immutable (exact dotted name, source line) witnesses.

    A quoted dotted mapping key follows Spring's flattened-property spelling;
    case and every path component remain exact. No sequence-index semantics,
    merge keys, wildcard expansion or relaxed binding are inferred.
    """
    found = []
    for body, first_line in yaml_blocks(markdown):
        try:
            if any(isinstance(t, (AliasToken, AnchorToken, DirectiveToken, TagToken))
                   for t in yaml.scan(body, Loader=yaml.SafeLoader)):
                continue
            nodes = list(yaml.compose_all(body, Loader=yaml.SafeLoader))
            block_found = []
            for root in nodes:
                if not isinstance(root, MappingNode):
                    raise ValueError('root must be a mapping')
                paths = set()
                def walk(node, prefix):
                    if not isinstance(node, MappingNode):
                        raise ValueError('only mappings with scalar leaves supported')
                    keys = set()
                    for key, value in node.value:
                        if not isinstance(key, ScalarNode) or key.tag != 'tag:yaml.org,2002:str':
                            raise ValueError('non-string mapping key')
                        name = key.value
                        if not _SEGMENT.fullmatch(name) or name in keys:
                            raise ValueError('duplicate or unsupported mapping key')
                        keys.add(name)
                        path = prefix + (name,)
                        if isinstance(value, MappingNode):
                            walk(value, path)
                        elif isinstance(value, ScalarNode):
                            dotted = '.'.join(path)
                            if dotted in paths:
                                raise ValueError('ambiguous flattened path')
                            paths.add(dotted)
                            if _DOTTED.fullmatch(dotted):
                                block_found.append((dotted, first_line + key.start_mark.line))
                        else:
                            raise ValueError('sequence/complex value not supported')
                walk(root, ())
            found.extend(block_found)
        except (yaml.YAMLError, ValueError, RecursionError):
            # Never salvage part of a malformed/ambiguous block.
            continue
    return tuple(found)


def yaml_has_dotted_property(markdown, entity):
    return bool(_DOTTED.fullmatch(entity)) and any(
        entity == name for name, _line in yaml_property_witnesses(markdown))
