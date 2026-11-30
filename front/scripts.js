const API = 'http://127.0.0.1:5000';

const EXEMPLOS = {
  normal: { tipo: 'M', temp_ar_k: 298.1, temp_processo_k: 308.6, rotacao_rpm: 1551, torque_nm: 42.8, desgaste_min: 20 },
  sobrecarga: { tipo: 'L', temp_ar_k: 298.9, temp_processo_k: 309.1, rotacao_rpm: 1310, torque_nm: 62.4, desgaste_min: 215 },
  calor: { tipo: 'L', temp_ar_k: 302.8, temp_processo_k: 310.9, rotacao_rpm: 1350, torque_nm: 52.3, desgaste_min: 90 },
};

const formulario = document.getElementById('formulario');
const caixaErro = document.getElementById('erro');
const caixaResultado = document.getElementById('resultado');

function preencher(exemplo) {
  Object.entries(EXEMPLOS[exemplo]).forEach(([campo, valor]) => {
    formulario.elements[campo].value = valor;
  });
  caixaResultado.hidden = true;
}

function lerFormulario() {
  const dados = { tipo: formulario.elements.tipo.value };
  ['temp_ar_k', 'temp_processo_k', 'rotacao_rpm', 'torque_nm', 'desgaste_min'].forEach((campo) => {
    dados[campo] = Number(formulario.elements[campo].value);
  });
  return dados;
}

function mostrarErro(mensagem) {
  caixaErro.textContent = mensagem;
  caixaErro.hidden = false;
  caixaResultado.hidden = true;
}

function mostrarResultado(resultado) {
  caixaErro.hidden = true;
  caixaResultado.hidden = false;
  caixaResultado.classList.toggle('com-falha', resultado.classe === 1);
  caixaResultado.classList.toggle('sem-falha', resultado.classe === 0);
  document.getElementById('rotulo').textContent = resultado.rotulo;
  document.getElementById('probabilidade').textContent = resultado.probabilidade_falha === null
    ? ''
    : `Probabilidade estimada de falha: ${(resultado.probabilidade_falha * 100).toLocaleString('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })}%`;
}

async function prever(evento) {
  evento.preventDefault();
  if (!formulario.checkValidity()) {
    mostrarErro('Preencha todos os campos dentro das faixas indicadas.');
    return;
  }
  try {
    const resposta = await fetch(`${API}/predicao`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(lerFormulario()),
    });
    if (!resposta.ok) {
      mostrarErro(`A API recusou os dados (HTTP ${resposta.status}). Confira as faixas dos campos.`);
      return;
    }
    mostrarResultado(await resposta.json());
  } catch (erro) {
    mostrarErro('Não foi possível falar com a API. Ela está rodando em 127.0.0.1:5000?');
  }
}

async function carregarModelo() {
  try {
    const resposta = await fetch(`${API}/modelo`);
    const modelo = await resposta.json();
    document.getElementById('algoritmo').textContent = modelo.algoritmo;
    const nomes = { f1: 'F1', recall: 'Recall', precisao: 'Precisão', acuracia: 'Acurácia' };
    document.getElementById('metricas').textContent = Object.entries(modelo.metricas_teste)
      .map(([chave, valor]) => `${nomes[chave] || chave}: ${valor.toLocaleString('pt-BR', { minimumFractionDigits: 3 })}`)
      .join(' | ');
  } catch (erro) {
    document.getElementById('algoritmo').textContent = 'API indisponível';
  }
}

document.querySelectorAll('[data-exemplo]').forEach((botao) => {
  botao.addEventListener('click', () => preencher(botao.dataset.exemplo));
});
formulario.addEventListener('submit', prever);
preencher('normal');
carregarModelo();
