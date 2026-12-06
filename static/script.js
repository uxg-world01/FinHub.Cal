async function analyze() {
  const symbol = document.getElementById("symbol").value.trim();
  if (!symbol) return;
  document.getElementById("loading").style.display = "block";
  document.getElementById("error").textContent = "";
  document.getElementById("dashboard").style.display = "none";

  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({symbol})
    });
    const data = await res.json();
    if (data.error) throw new Error(data.error);

    document.getElementById("title").textContent =
      `${data.symbol} — ${data.asset_type} | Close: ${data.last_close}`;
    document.getElementById("bias").textContent = `Bias: ${data.bias}`;

    document.getElementById("levels").textContent =
      JSON.stringify(data.levels, null, 2);
    document.getElementById("range").textContent =
      JSON.stringify(data.range, null, 2);
    document.getElementById("orb").textContent =
      JSON.stringify(data.opening_range, null, 2);

    const times = document.getElementById("times");
    times.innerHTML = "";
    data.turning_time_windows.forEach(t => {
      const li = document.createElement("li"); li.textContent = t;
      times.appendChild(li);
    });

    const news = document.getElementById("news");
    news.innerHTML = "";
    data.news.forEach(n => {
      const li = document.createElement("li");
      li.innerHTML = `<a href="${n.url || '#'}" target="_blank">${n.headline || n.note || 'No headline'}</a>
                      <small>${n.source || ''} ${n.sentiment || ''}</small>`;
      news.appendChild(li);
    });

    document.getElementById("dashboard").style.display = "block";
  } catch (e) {
    document.getElementById("error").textContent = e.message;
  } finally {
    document.getElementById("loading").style.display = "none";
  }
}