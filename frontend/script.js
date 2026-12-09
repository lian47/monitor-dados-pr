const API_URL = "http://127.0.0.1:5000/api";
let chartInstance = null;

const btnAtualizar = document.getElementById("btnAtualizar");
btnAtualizar.addEventListener("click", executarNovoETL);

async function carregarDashboard() {
    await carregarResumo();
    await carregarHistorico();
}

async function carregarResumo() {
    try {
        const resposta = await fetch(`${API_URL}/resumo`);
        const dados = await resposta.json();

        const container = document.getElementById("cardsResumo");
        container.innerHTML = "";

        const cidades = [];
        const medias = [];

        dados.forEach(item => {
            cidades.push(item.cidade);
            medias.push(Number(item.media_temp));

            container.innerHTML += `
                <div class="card">
                    <h3>${item.cidade}</h3>
                    <div class="temp">${item.media_temp}°C</div>
                    <div class="detalhes">
                        Mín: ${item.min_temp}°C | Máx: ${item.max_temp}°C <br>
                        Total de coletas: ${item.total_coletas}
                    </div>
                </div>
            `;
        });

        renderizarGrafico(cidades, medias);
    } catch (erro) {
        console.error("Erro ao carregar resumo:", erro);
    }
}

async function carregarHistorico() {
    try {
        const resposta = await fetch(`${API_URL}/clima`);
        const registros = await resposta.json();

        const tbody = document.getElementById("tabelaHistorico");
        tbody.innerHTML = "";

        registros.forEach(reg => {
            tbody.innerHTML += `
                <tr>
                    <td>#${reg.id}</td>
                    <td><strong>${reg.cidade}</strong></td>
                    <td>${reg.temperatura}°C</td>
                    <td>${reg.velocidade_vento} km/h</td>
                    <td>${reg.condicao}</td>
                    <td>${reg.data_coleta}</td>
                </tr>
            `;
        });
    } catch (erro) {
        console.error("Erro ao carregar histórico:", erro);
    }
}

function renderizarGrafico(labels, valores) {
    const ctx = document.getElementById("graficoTemperatura").getContext("2d");

    if (chartInstance) {
        chartInstance.destroy();
    }

    chartInstance = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Temperatura Média (°C)",
                data: valores,
                backgroundColor: ["#F5F5F7", "#A1A1AA", "#71717A"],
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: "#A1A1AA" },
                    grid: { color: "#2A2A2D" }
                },
                x: {
                    ticks: { color: "#F5F5F7" },
                    grid: { display: false }
                }
            }
        }
    });
}

async function executarNovoETL() {
    btnAtualizar.disabled = true;
    btnAtualizar.innerText = "Coletando dados...";

    try {
        const resposta = await fetch(`${API_URL}/atualizar`, { method: "POST" });
        if (!resposta.ok) {
            throw new Error("Falha na resposta da API");
        }
        await carregarDashboard();
    } catch (erro) {
        alert("Erro ao conectar na API. Verifique se o backend/api.py está rodando.");
        console.error(erro);
    } finally {
        btnAtualizar.disabled = false;
        btnAtualizar.innerText = "Atualizar Dados (Rodar ETL)";
    }
}

carregarDashboard();