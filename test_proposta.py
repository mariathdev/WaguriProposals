import json
import tempfile
import unittest
from pathlib import Path

from docx import Document

from gerar_proposta import ROOT, gerar, preparar


class Propostas(unittest.TestCase):
    def setUp(self):
        self.dados = json.loads((ROOT / 'exemplo.json').read_text(encoding='utf-8'))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def test_total_nos_dois_formatos(self):
        word, pagina = gerar(self.dados, self.dir)
        self.assertIn('6.900,00', pagina.read_text(encoding='utf-8'))
        documento = Document(word)
        self.assertIn('6.900,00', documento.paragraphs[-1].text)
        self.assertEqual(documento.tables[0].cell(3, 3).text, 'R$ 900,00')

    def test_marca_e_escape(self):
        self.dados.update(empresa='Estúdio A & B', cliente='<teste>')
        word, pagina = gerar(self.dados, self.dir)
        self.assertIn('&lt;teste&gt;', pagina.read_text(encoding='utf-8'))
        self.assertFalse(Document(word).inline_shapes)

    def test_referencia_duplicada(self):
        gerar(self.dados, self.dir)
        with self.assertRaises(FileExistsError):
            gerar(self.dados, self.dir)

    def test_referencia_fora_da_pasta(self):
        with self.assertRaises(ValueError):
            preparar(dict(self.dados, referencia='../cliente'))

    def test_totais_invalidos(self):
        for qtd, valor in [(0, '20'), (1, '-1'), (True, '30'), (1, '1.009')]:
            with self.subTest(qtd=qtd, valor=valor), self.assertRaises(ValueError):
                self.dados['itens'][0].update(quantidade=qtd, valor=valor)
                preparar(self.dados)
