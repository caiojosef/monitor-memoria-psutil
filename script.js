async function carregarDados() {
  try {
    const resposta = await fetch("memoria.json?_=" + Date.now());
    if (!resposta.ok) {
      throw new Error("Não foi possível carregar memoria.json");
    }

    const historico = await resposta.json();

    // guarda no localStorage para manter um "cache" no navegador
    localStorage.setItem("historicoMemoria", JSON.stringify(historico));

    if (historico.length === 0) {
      return;
    }

    const ultima = historico[historico.length - 1];

    // Preenche os cards
    document.getElementById("mem-total").textContent = `${ultima.total_gb} GB`;
    document.getElementById("mem-disponivel").textContent = `${ultima.disponivel_gb} GB`;
    document.getElementById("mem-usada").textContent = `${ultima.usado_gb} GB`;
    document.getElementById("mem-percentual").textContent = `${ultima.percentual}%`;

    // Barra de progresso
    const fill = document.getElementById("progress-fill");
    fill.style.width = `${ultima.percentual}%`;

    // Ajusta cor geral conforme uso
    if (ultima.percentual < 60) {
      fill.style.filter = "hue-rotate(0deg)";
    } else if (ultima.percentual < 80) {
      fill.style.filter = "hue-rotate(40deg)";
    } else {
      fill.style.filter = "hue-rotate(80deg)";
    }

    document.getElementById("ultima-atualizacao").textContent =
      `Última medição: ${ultima.timestamp}`;

    // Monta o histórico
    const lista = document.getElementById("lista-historico");
    lista.innerHTML = "";
    historico
      .slice()
      .reverse()
      .forEach(item => {
        const li = document.createElement("li");
        li.textContent = `${item.timestamp} — ${item.percentual}% de uso (${item.usado_gb} GB / ${item.total_gb} GB)`;
        lista.appendChild(li);
      });

  } catch (err) {
    console.error(err);
    const cache = localStorage.getItem("historicoMemoria");
    if (cache) {
      console.log("Carregando dados do localStorage (cache).");
      const historico = JSON.parse(cache);
      
    }
  }
}

// carrega ao abrir a página
carregarDados();


setInterval(carregarDados, 15000);
