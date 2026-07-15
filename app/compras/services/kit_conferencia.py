import os
import re
import io
import zipfile
from copy import deepcopy
from docx import Document
from docx.oxml.ns import qn
from django.db import models
from ..models import Compra, ModeloDocumento, ArquivoConferencia
from .excel_conferencia import ExcelConferenciaService
from compras.utils.string_utils import StringUtils


class KitConferenciaService:

    @classmethod
    def substituir_texto(cls, paragraph, target, replacement):
        if not target or target not in paragraph.text:
            return False
        if target == replacement:
            return False

        replaced = False
        for run in paragraph.runs:
            if target in run.text:
                run.text = run.text.replace(target, replacement)
                replaced = True
        if replaced:
            return True

        text = paragraph.text
        idx = text.find(target)
        max_loops = text.count(target)
        loop_count = 0

        while idx != -1 and loop_count < max_loops:
            loop_count += 1
            start_run_idx = -1
            end_run_idx = -1
            current_len = 0

            for i, run in enumerate(paragraph.runs):
                run_len = len(run.text)
                if start_run_idx == -1 and current_len + run_len > idx:
                    start_run_idx = i
                if end_run_idx == -1 and current_len + run_len >= idx + len(target):
                    end_run_idx = i
                    break
                current_len += run_len

            if start_run_idx != -1 and end_run_idx != -1:
                combined_text = ""
                for i in range(start_run_idx, end_run_idx + 1):
                    combined_text += paragraph.runs[i].text

                local_idx = combined_text.find(target)
                if local_idx != -1:
                    new_combined = combined_text[:local_idx] + replacement + combined_text[local_idx + len(target):]
                    paragraph.runs[start_run_idx].text = new_combined
                    for i in range(start_run_idx + 1, end_run_idx + 1):
                        paragraph.runs[i].text = ""
            else:
                break

            text = paragraph.text
            idx = text.find(target)

        return True

    @classmethod
    def _preencher_paragrafo(cls, paragraph, context):
        for key, value in context.items():
            placeholder = f"{{{{ {key} }}}}"
            cls.substituir_texto(paragraph, placeholder, str(value))

    @classmethod
    def _preencher_tabela_geral(cls, table, context):
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    cls._preencher_paragrafo(paragraph, context)

    @classmethod
    def _remover_linhas_template_tag(cls, table):
        linhas_para_remover = []
        for row_idx, row in enumerate(table.rows):
            for cell in row.cells:
                if '{%' in cell.text:
                    linhas_para_remover.append(row_idx)
                    break
        for row_idx in reversed(linhas_para_remover):
            table._tbl.remove(table._tbl.tr_lst[row_idx])
        return linhas_para_remover

    @classmethod
    def _preencher_tabela_itens(cls, table, itens, template_row_idx=2):
        linhas_removidas = cls._remover_linhas_template_tag(table)
        if linhas_removidas:
            template_row_idx -= sum(1 for idx in linhas_removidas if idx < template_row_idx)

        if not itens or template_row_idx >= len(table.rows):
            return

        template_row = table.rows[template_row_idx]
        template_tr_xml = deepcopy(template_row._tr)

        last_row_idx = len(table.rows) - 1
        for i in range(last_row_idx, template_row_idx - 1, -1):
            tbl = table._tbl
            tbl.remove(tbl.tr_lst[i])

        for item in itens:
            new_tr = deepcopy(template_tr_xml)
            table._tbl.append(new_tr)
            new_row = table.rows[-1]

            for cell_idx, cell in enumerate(new_row.cells):
                for paragraph in cell.paragraphs:
                    for key, value in item.items():
                        placeholder = f"{{{{ item.{key} }}}}"
                        cls.substituir_texto(paragraph, placeholder, str(value))

    @classmethod
    def preencher_docx(cls, docx_path, compra):
        itens = []
        for demanda in compra.demandas.all():
            for item in demanda.itens.all():
                itens.append({
                    'numero_demanda': demanda.numero_demanda or '',
                    'centro_gerencial': demanda.centro_gerencial or '',
                    'grupo_orcamentario': demanda.grupo_orcamentario or '',
                    'numero_ordem': item.numero_ordem or '',
                    'quantidade': item.quantidade or '',
                    'unidade_medida': item.unidade_medida or '',
                    'codigo_comprasgov': item.codigo_comprasgov or '',
                    'descricao': item.descricao or '',
                    'item_despesa': item.item_despesa or '',
                    'valor_unitario_previsto_brl': item.valor_medio_brl or '',
                })

        context = {
            'numero_sei': compra.numero_sei or '',
            'numero_compra': compra.numero_compra or '',
            'objeto': compra.objeto or '',
            'modalidade': (compra.modalidade or '').upper(),
            'tipo': compra.get_tipo_display() or '',
            'nome_agente_contratacao': compra.nome_agente_contratacao or '',
            'valor_total_previsto_brl': compra.valor_total_previsto_brl or '',
        }

        doc = Document(docx_path)

        for paragraph in doc.paragraphs:
            cls._preencher_paragrafo(paragraph, context)

        for table_idx, table in enumerate(doc.tables):
            is_tabela_itens = any(
                '{{ item.' in cell.text
                for row in table.rows
                for cell in row.cells
            )
            if is_tabela_itens:
                template_row_idx = None
                for row_idx, row in enumerate(table.rows):
                    if any('{{ item.' in cell.text for cell in row.cells):
                        template_row_idx = row_idx
                        break
                if template_row_idx is not None:
                    cls._preencher_tabela_geral(table, context)
                    cls._preencher_tabela_itens(table, itens, template_row_idx)
            else:
                cls._preencher_tabela_geral(table, context)

        for section in doc.sections:
            for paragraph in section.header.paragraphs:
                cls._preencher_paragrafo(paragraph, context)
            for paragraph in section.footer.paragraphs:
                cls._preencher_paragrafo(paragraph, context)

        output_io = io.BytesIO()
        doc.save(output_io)
        output_io.seek(0)
        return output_io

    @staticmethod
    def generate_kit(compra_id):
        compra = Compra.objects.prefetch_related('demandas__itens').get(pk=compra_id)
        modalidade_upper = (compra.modalidade or "").upper()

        modelos = ModeloDocumento.objects.filter(modalidade=compra.modalidade)

        modelos_filtrados = []
        for modelo in modelos:
            if modelo.categoria in (ModeloDocumento.Categoria.TR, ModeloDocumento.Categoria.CONTRATO):
                if modelo.tipo and modelo.tipo != compra.tipo:
                    continue
            modelos_filtrados.append(modelo)

        arquivos_conferencia = ArquivoConferencia.objects.filter(
            models.Q(modalidade=compra.modalidade) | models.Q(modalidade='TODAS')
        )

        zip_io = io.BytesIO()
        with zipfile.ZipFile(zip_io, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for modelo in modelos_filtrados:
                if not modelo.arquivo or not os.path.exists(modelo.arquivo.path):
                    continue
                arquivo_path = modelo.arquivo.path
                arquivo_nome = os.path.basename(arquivo_path)
                zip_file.write(arquivo_path, arquivo_nome)

            for arq_conf in arquivos_conferencia:
                if not arq_conf.arquivo or not os.path.exists(arq_conf.arquivo.path):
                    continue
                if arq_conf.tipo_arquivo == ArquivoConferencia.TipoArquivo.DOCX:
                    arquivo_path = arq_conf.arquivo.path
                    arquivo_nome = os.path.basename(arquivo_path)
                    try:
                        docx_io = KitConferenciaService.preencher_docx(arquivo_path, compra)
                        zip_file.writestr(arquivo_nome, docx_io.getvalue())
                    except Exception as e:
                        print(f"Erro ao preencher DOCX {arquivo_nome}: {e}")
                        zip_file.write(arquivo_path, arquivo_nome)

            arq_xlsx = ArquivoConferencia.objects.filter(
                models.Q(modalidade=compra.modalidade) | models.Q(modalidade='TODAS'),
                tipo_arquivo=ArquivoConferencia.TipoArquivo.XLSX,
            ).first()

            if arq_xlsx and arq_xlsx.arquivo:
                xlsx_nome = os.path.basename(arq_xlsx.arquivo.name)
                xlsx_io = ExcelConferenciaService.generate_excel(compra.id)
                if xlsx_io:
                    zip_file.writestr(xlsx_nome, xlsx_io.getvalue())

        zip_io.seek(0)

        ano_sei, num_sei = StringUtils.parse_sei(compra.numero_sei)
        if ano_sei and num_sei:
            if 'PREGÃO' in modalidade_upper or 'PREGAO' in modalidade_upper:
                zip_filename = f"Pregão {ano_sei}--SEI {num_sei} - {compra.objeto}.zip"
            else:
                zip_filename = f"{ano_sei} - SEI {num_sei} - {compra.objeto}.zip"
        else:
            clean_objeto = re.sub(r'[^\w\s-]', '', compra.objeto)[:50]
            zip_filename = f"KIT_CONFERENCIA_{compra.numero_compra.replace('/', '_')}_{clean_objeto}.zip"

        return zip_io, zip_filename
