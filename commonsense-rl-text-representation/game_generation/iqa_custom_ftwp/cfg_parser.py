import re
import glob


def parse_delimited_value(text, delimiter, next_delimiter=None):
    next_delimiter = next_delimiter or delimiter
    delimiter = re.escape(delimiter)
    next_delimiter = re.escape(next_delimiter)
    regex = delimiter + '(.+?)' + next_delimiter
    return re.search(regex, text).group(1)


class CFGRule:
    prefix_separator = ":"
    suffix_separator = ";"
    adj_separator = "|"
    expansion_delimiter = '#'
    entity_type_delimiters = ('(', ')')

    def __init__(self, text):
        self.rule = text.strip()
        self.prefix = None
        self.suffix = None
        if CFGRule.prefix_separator in text:
            split = self._split_prefix()
            if len(split) >= 2:
                self.prefix = split[0]
                self.suffix = split[1]

    def _split_prefix(self):
        return self.rule.split(CFGRule.prefix_separator, 1)

    @property
    def is_noun_rule(self):
        return self.prefix is not None and \
               "_desc" not in self.prefix and \
               "_dec" not in self.prefix and \
               "_noun" in self.prefix

    @property
    def is_adj_rule(self):
        return self.prefix is not None and '_adj' in self.prefix

    @property
    def entity_type(self):
        return parse_delimited_value(self.prefix, *CFGRule.entity_type_delimiters)

    @property
    def suffix_items(self):
        return [i.strip() for i in self.suffix.split(CFGRule.suffix_separator)]

    @property
    def terminals(self):
        return {i for i in self.suffix_items if CFGRule.is_proper_terminal(i)}

    @property
    def non_terminals(self):
        return {i for i in self.suffix_items if not CFGRule.is_terminal(i)}

    @staticmethod
    def is_terminal(symbol):
        return symbol.count(CFGRule.expansion_delimiter) < 2

    @staticmethod
    def is_proper_terminal(n):
        return CFGRule.is_terminal(n) and n.strip() and n.strip() != 'None'

    def __repr__(self):
        return self.rule

    def __str__(self):
        return self.rule


class CFGParser:
    def __init__(self, path):
        files = glob.glob(path)
        self.rules = []
        for file_path in files:
            print('Reading', file_path)
            with open(file_path, 'r') as f:
                current_rules = [CFGRule(line) for line in f.readlines()]
                self.rules += current_rules

    def find_rule_by_prefix(self, prefix):
        prefix = prefix.strip()
        return next(r for r in self.rules if r.prefix == prefix)

    def noun_rules(self):
        return {r for r in self.rules if r.is_noun_rule}

    def expand(self, symbol):
        if CFGRule.is_proper_terminal(symbol):
            return set([symbol.strip()])
        if CFGRule.is_terminal(symbol):
            return set()
        rule_prefix = parse_delimited_value(symbol, CFGRule.expansion_delimiter)
        rule = self.find_rule_by_prefix(rule_prefix)
        items = rule.suffix_items
        sep = CFGRule.expansion_delimiter
        del_prefix = sep + rule_prefix + sep
        expanded = {symbol.replace(del_prefix, i, 1) for i in items}
        return set.union(*[self.expand(s) for s in expanded])

    def extract_entities(self):
        entities = set()
        for r in self.noun_rules():
            entities |= {(n, r.entity_type) for n in r.terminals}
            for symbol in r.non_terminals:
                if not self._adj_noun_clause(symbol):
                    entities |= {(n, r.entity_type) for n in self.expand(symbol)}
        return entities

    @staticmethod
    def _adj_noun_clause(symbol):
        if CFGRule.adj_separator in symbol:
            split = symbol.split(CFGRule.adj_separator, 1)
            return "_adj" in split[0] and "_noun" in split[1]
        return False


def main():
    grammar_path = './textworld_data/text_grammars/house_*.twg'
    output_file = "entities.csv"
    grammar = CFGParser(grammar_path)
    entities = grammar.extract_entities()
    print("Saving output to", output_file)
    with open(output_file, "w") as f:
        f.writelines(f"{e[0]},{e[1]}\n" for e in entities)


if __name__ == "__main__":
    main()
