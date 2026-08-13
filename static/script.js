const form = document.getElementById('predictionForm');
const statusPill = document.getElementById('statusPill');
const afluenciaValue = document.getElementById('afluenciaValue');
const categoriaBadge = document.getElementById('categoriaBadge');
const emojiBadge = document.getElementById('emojiBadge');
const baseValue = document.getElementById('baseValue');
const factorValue = document.getElementById('factorValue');
const recomendacionText = document.getElementById('recomendacionText');
const factoresList = document.getElementById('factoresList');

async function checkModelHealth() {
  try {
    const response = await fetch('/health');
    const data = await response.json();
    if (data.status === 'ok') {
      statusPill.textContent = 'Modelo listo';
      statusPill.style.borderColor = 'rgba(49, 208, 170, 0.5)';
      statusPill.style.background = 'rgba(49, 208, 170, 0.12)';
      statusPill.style.color = '#bafce8';
    } else {
      statusPill.textContent = 'Modelo no cargado';
      statusPill.style.borderColor = 'rgba(255, 180, 84, 0.5)';
      statusPill.style.background = 'rgba(255, 180, 84, 0.12)';
      statusPill.style.color = '#ffe2b2';
    }
  } catch (error) {
    statusPill.textContent = 'Sin conexión';
    statusPill.style.borderColor = 'rgba(255, 96, 96, 0.5)';
    statusPill.style.background = 'rgba(255, 96, 96, 0.12)';
    statusPill.style.color = '#ffd0d0';
  }
}

function buildPayload(formData) {
  const payload = {};
  for (const [key, value] of formData.entries()) {
    const isCheckbox = formData.getAll(key).length > 0 && value === '1';
    payload[key] = isCheckbox ? 1 : Number(value);
  }

  if (!payload.Es_Feriado) payload.Es_Feriado = 0;
  if (!payload.Es_Vacaciones) payload.Es_Vacaciones = 0;
  if (!payload.Es_Normal) payload.Es_Normal = 0;
  if (!payload.Es_Puente) payload.Es_Puente = 0;

  payload.provincia = payload.provincia || 'Pichincha';
  return payload;
}

function renderFactors(factors) {
  const entries = Object.entries(factors || {});
  factoresList.innerHTML = entries
    .map(([key, value]) => `<li>${key}: ${Number(value).toFixed(3)}</li>`)
    .join('');
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();

  const formData = new FormData(form);
  const payload = buildPayload(formData);

  statusPill.textContent = 'Prediciendo...';

  try {
    const response = await fetch('/api/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!data.success) {
      throw new Error(data.error || 'Error en la predicción');
    }

    afluenciaValue.textContent = `${data.afluencia}`;
    baseValue.textContent = `${data.prediccion_base}`;
    factorValue.textContent = `${data.factor_total}`;
    categoriaBadge.textContent = `${data.categoria}`;
    emojiBadge.textContent = `${data.emoji}`;
    recomendacionText.textContent = data.recomendacion;
    renderFactors(data.factores_aplicados);

    statusPill.textContent = 'Predicción exitosa';
    statusPill.style.borderColor = 'rgba(49, 208, 170, 0.5)';
    statusPill.style.background = 'rgba(49, 208, 170, 0.12)';
    statusPill.style.color = '#bafce8';
  } catch (error) {
    statusPill.textContent = 'Error de predicción';
    statusPill.style.borderColor = 'rgba(255, 96, 96, 0.5)';
    statusPill.style.background = 'rgba(255, 96, 96, 0.12)';
    statusPill.style.color = '#ffd0d0';
    recomendacionText.textContent = error.message;
  }
});

checkModelHealth();
