import pandas as pd
import requests
import time
import xlrd
from datetime import datetime, timedelta
from typing import Dict, Any, List

class GestaoClickAPI:
    """
    Classe responsável por gerenciar a comunicação com a API do GestãoClick.
    Segue boas práticas como SRP e DRY, abstraindo lógica de autenticação e requisições.
    """
    def __init__(self, access_token: str, secret_access_token: str):
        self.base_url = "https://api.beteltecnologia.com"
        self.headers = {
            "Content-Type": "application/json",
            "access-token": access_token,
            "secret-access-token": secret_access_token
        }
        self.requests_count = 0
        self.last_request_time = None
        self.daily_limit = 30000
        self.rate_limit = 3  # 3 requisições por segundo
        self.daily_reset_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    
    def _check_rate_limit(self):
        """ Verifica e controla a taxa de requisições por segundo """
        now = datetime.now()
        if self.last_request_time and (now - self.last_request_time).total_seconds() < 1 / self.rate_limit:
            time.sleep(1 / self.rate_limit - (now - self.last_request_time).total_seconds())
        self.last_request_time = datetime.now()
    
    def _check_daily_limit(self):
        """ Verifica e controla o limite diário de requisições """
        if datetime.now() >= self.daily_reset_time:
            self.requests_count = 0
            self.daily_reset_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        
        if self.requests_count >= self.daily_limit:
            raise Exception("Limite diário de requisições atingido.")
    
    def post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """ Método genérico para POST na API """
        self._check_rate_limit()
        self._check_daily_limit()
        
        response = requests.post(f"{self.base_url}{endpoint}", json=data, headers=self.headers)
        response.raise_for_status()
        
        self.requests_count += 1
        return response.json()

    def inserir_produto(self, produto: Dict[str, Any]) -> Dict[str, Any]:
        """ Insere um produto no sistema """
        return self.post("/produtos", produto)
    
    def inserir_fornecedor(self, fornecedor: Dict[str, Any]) -> Dict[str, Any]:
        """ Insere um fornecedor no sistema """
        return self.post("/fornecedores", fornecedor)

class AutomacaoGestaoClick:
    """
    Classe responsável por orquestrar a leitura da planilha e envio de dados.
    """
    def __init__(self, api_client: GestaoClickAPI, planilha_path: str):
        self.api_client = api_client
        self.planilha_path = planilha_path
        self.fornecedores_df = None
        self.produtos_df = None
    
    def carregar_planilha_produtos(self):
        """ Lê a planilha de produtos """
        workbook = xlrd.open_workbook(self.planilha_path, ignore_workbook_corruption=True)

        self.produtos_df = pd.read_excel(workbook, sheet_name="Produtos")
    
    def carregar_planilha_contatos(self):
        """ Lê a planilha de fornecedores """
        workbook = xlrd.open_workbook(self.planilha_path, ignore_workbook_corruption=True)

        self.fornecedores_df = pd.read_excel(workbook, sheet_name="Contatos")
    
    def processar_e_enviar_produtos(self):
        """ Processa os prdutos e envia para a API """
        for _, row in self.produtos_df.iterrows():
            produto = {
                "nome": row["Descrição"],
                "codigo_interno": str(row["Código (SKU)"]),
                "codigo_barra": str(row["GTIN/EAN"]) if not pd.isna(row["GTIN/EAN"]) else "",
                "largura": str(row["Largura embalagem"]) if not pd.isna(row["Largura embalagem"]) else "0",
                "altura": str(row["Altura embalagem"]) if not pd.isna(row["Altura embalagem"]) else "0",
                "comprimento": str(row["Comprimento embalagem"]) if not pd.isna(row["Comprimento embalagem"]) else "0",
                "ativo": "1" if row["Situação"] == "Ativo" else "0",
                # "grupo_id": "803218",  # Definir um grupo fixo se necessário
                "nome_grupo": str(row["Marca"]),
                "descricao": row["Descrição complementar"] if not pd.isna(row["Descrição complementar"]) else row["Descrição"],
                "estoque": str(row["Estoque"]),
                "valor_custo": str(row["Preço de custo"]) if not pd.isna(row["Preço de custo"]) else "0",
                "valor_venda": str(row["Preço"]),
                "ncm": str(row["Classificação fiscal"]),
                "cest": str(row["CEST"]) if not pd.isna(row["CEST"]) else "",
                "peso_liquido": str(row["Peso líquido (Kg)"]) if not pd.isna(row["Peso líquido (Kg)"]) else "0",
                "peso_bruto": str(row["Peso bruto (Kg)"]) if not pd.isna(row["Peso bruto (Kg)"]) else "0",
                "valor_aproximado_tributos": "1,00",  # Valor fixo
                "valor_fixo_pis": "1,0000",  # Valor fixo
                "valor_fixo_pis_st": "3.00",  # Valor fixo
                "valor_fixo_confins": "4.00",  # Valor fixo
                "valor_fixo_confins_st": "6.00",  # Valor fixo
                "fornecedores": [
                    {"fornecedor_id": "3619354"}
                ]
            }
            
            try:
                response_produto = self.api_client.inserir_produto(produto)
                print(f"Produto inserido: {response_produto}")
            except Exception as e:
                print(produto)
                print(f"Erro ao inserir produto: {e}")
                break
    
    def processar_e_enviar_forncedores(self):
        """ Processa os fornecedores e envia para a API """
        for _, row in self.fornecedores_df.iterrows():
            # Filtra apenas fornecedores (baseado na coluna "Tipos de Contatos")
            if row["Tipos de Contatos"] == "Fornecedor|":
                fornecedor = {
                    "tipo_pessoa": "PJ" if row["Tipo pessoa"] == "Pessoa Jurídica" else "PF",
                    "nome": row["Nome"],
                    "razao_social": row["Fantasia"] if pd.notna(row["Fantasia"]) else row["Nome"],
                    "cnpj": row["CNPJ / CPF"] if pd.notna(row["CNPJ / CPF"]) else "",
                    "inscricao_estadual": row["IE / RG"] if pd.notna(row["IE / RG"]) else "",
                    "inscricao_municipal": "",
                    "cpf": "",
                    "rg": "",
                    "data_nascimento": "",
                    "telefone": row["Fone"] if pd.notna(row["Fone"]) else "",
                    "celular": row["Celular"] if pd.notna(row["Celular"]) else "",
                    "fax": row["Fax"] if pd.notna(row["Fax"]) else "",
                    "email": row["E-mail"] if pd.notna(row["E-mail"]) else "",
                    "ativo": "1" if row["Situação"] == "Ativo" else "0",
                    "contatos": [],  # Adicione contatos se necessário
                    "enderecos": [
                        {
                            "endereco": {
                                "cep": row["CEP"] if pd.notna(row["CEP"]) else "",
                                "logradouro": row["Endereço"] if pd.notna(row["Endereço"]) else "",
                                "numero": str(row["Número"]) if pd.notna(row["Número"]) else "",
                                "complemento": row["Complemento"] if pd.notna(row["Complemento"]) else "",
                                "bairro": row["Bairro"] if pd.notna(row["Bairro"]) else "",
                                "nome_cidade": row["Cidade"] if pd.notna(row["Cidade"]) else "",
                                "estado": row["Estado"] if pd.notna(row["Estado"]) else ""
                            }
                        }
                    ]
                }
                
                try:
                    response_fornecedor = self.api_client.inserir_fornecedor(fornecedor)
                    print(f"Fornecedor inserido: {response_fornecedor}")
                except Exception as e:
                    print(fornecedor)
                    print(f"Erro ao inserir fornecedor: {e}")
                    break

# Configuração e execução
secret_access_token = "77e5532e64cca2c7749745d4b0be865949448b16"
access_token = "b9f4ef03663f84db96798dfc86478faee8489af0"
planilha = "produtos2.xls"  # Nome do arquivo da planilha
api_client = GestaoClickAPI(access_token=access_token, secret_access_token=secret_access_token)
automacao = AutomacaoGestaoClick(api_client, planilha)
# automacao.carregar_planilha_contatos()
# automacao.processar_e_enviar_forncedores()
automacao.carregar_planilha_produtos()
automacao.processar_e_enviar_produtos()
