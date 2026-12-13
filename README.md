<img src="https://raw.githubusercontent.com/DanielPortes/DanielPortes/refs/heads/main/assets/signal.svg" width="100%" alt="Daniel Fagundes · Senior Software Engineer">

I've spent **7+ years** building backends and distributed systems. As **Tech Lead at TEC.SCI**, I work on a platform that lets operators monitor and control fleets in real time.

I led the migration from a legacy Python backend to **Go**. Our team also cut daytime motor commands by **up to 14.26%**.

`Go` `Python` `C#` `TypeScript` · `PostgreSQL` `TimescaleDB` `Redis` · `RabbitMQ` `Docker`

**Open to senior backend and platform roles** · Remote or on-site · [Connect on LinkedIn](https://www.linkedin.com/in/danielfportes/)

<details>
<summary><strong>How the fleet platform works</strong></summary>

- **Runtime** — Go services process fleet telemetry and commands. RabbitMQ carries messages between services, and WebSockets push updates to dashboards.
- **Data** — PostgreSQL, TimescaleDB and Redis support the platform. I work on indexing, retention policies and cursor pagination.
- **Delivery** — I run integration tests and Go's race detector in CI, deploy Docker containers with GitHub Actions and monitor services with Prometheus and Grafana.

<img src="https://raw.githubusercontent.com/DanielPortes/DanielPortes/refs/heads/main/assets/architecture.svg" width="100%" alt="From integration tests and deployment to fleet messaging, Go services, storage and monitoring">

</details>

## Selected projects

<table>
  <tr>
    <td width="21%" align="center"><a href="https://github.com/DanielPortes/TCC"><img src="https://raw.githubusercontent.com/DanielPortes/DanielPortes/refs/heads/main/assets/forecast.svg" width="144" alt="PM2.5 forecasting repository"></a></td>
    <td>
      <strong><a href="https://github.com/DanielPortes/TCC">Air quality forecasting</a></strong> · Python, PyTorch, XGBoost<br>
      My UFJF thesis compares LSTM, Seq2Seq and XGBoost for 24-hour PM2.5 forecasts using 48 hours of observations.<br>
      <a href="https://github.com/DanielPortes/TCC/blob/master/docs/PROTOCOLO_EXPERIMENTAL.md">Methodology</a> · <a href="https://github.com/DanielPortes/TCC/blob/master/tests/test_data_leakage.py">Leakage tests</a>
    </td>
  </tr>
  <tr>
    <td width="21%" align="center"><a href="https://github.com/DanielPortes/LFA-web"><img src="https://raw.githubusercontent.com/DanielPortes/DanielPortes/refs/heads/main/assets/automata.svg" width="144" alt="LFA Web repository"></a></td>
    <td>
      <strong><a href="https://github.com/DanielPortes/LFA-web">LFA Web</a></strong> · TypeScript, React<br>
      Trace an automaton that accepts strings with an even number of ones. Try <code>101</code> and <code>111</code>.<br>
      <a href="https://danielportes.github.io/LFA-web/?automaton=eyJ0aXBvIjoiQUZEIiwiZXN0YWRvcyI6W3siaWQiOiJxMCIsIngiOjIzMCwieSI6MjIwLCJpc0ZpbmFsIjp0cnVlLCJpc0luaWNpYWwiOnRydWUsImxhYmVsIjoicTAifSx7ImlkIjoicTEiLCJ4Ijo0NTAsInkiOjIyMCwiaXNGaW5hbCI6ZmFsc2UsImlzSW5pY2lhbCI6ZmFsc2UsImxhYmVsIjoicTEifV0sInRyYW5zaWNvZXMiOlt7ImlkIjoidDAiLCJkZSI6InEwIiwicGFyYSI6InEwIiwic2ltYm9sbyI6IjAiLCJjdXJ2YXR1cmEiOjB9LHsiaWQiOiJ0MSIsImRlIjoicTAiLCJwYXJhIjoicTEiLCJzaW1ib2xvIjoiMSIsImN1cnZhdHVyYSI6NDV9LHsiaWQiOiJ0MiIsImRlIjoicTEiLCJwYXJhIjoicTEiLCJzaW1ib2xvIjoiMCIsImN1cnZhdHVyYSI6MH0seyJpZCI6InQzIiwiZGUiOiJxMSIsInBhcmEiOiJxMCIsInNpbWJvbG8iOiIxIiwiY3VydmF0dXJhIjo0NX1dfQ">Run the example</a> · <a href="https://danielportes.github.io/LFA-web/?tab=gramatica">Grammar lab</a>
    </td>
  </tr>
  <tr>
    <td width="21%" align="center"><a href="https://github.com/DanielPortes/Computacao_Evolucionista"><img src="https://raw.githubusercontent.com/DanielPortes/DanielPortes/refs/heads/main/assets/route.svg" width="144" alt="Optimization toolkit repository"></a></td>
    <td>
      <strong><a href="https://github.com/DanielPortes/Computacao_Evolucionista">Evolutionary computation</a></strong> · Python, uv, pytest<br>
      A genetic algorithm and an ant colony compete to find the shortest tour of 52 locations in Berlin.<br>
      <a href="https://github.com/DanielPortes/Computacao_Evolucionista/tree/master/src/ce/ex03_tsp">Compare solvers</a> · <a href="https://github.com/DanielPortes/Computacao_Evolucionista/blob/master/data/raw/tsp/berlin52.tsp">Route data</a>
    </td>
  </tr>
  <tr>
    <td width="21%" align="center"><a href="https://github.com/DanielPortes/doajf-app"><img src="https://raw.githubusercontent.com/DanielPortes/DanielPortes/refs/heads/main/assets/donation.svg" width="144" alt="DoaJF repository"></a></td>
    <td>
      <strong><a href="https://github.com/DanielPortes/doajf-app">DoaJF</a></strong> · React, Supabase, Tailwind CSS<br>
      Donors pledge food baskets and social workers track each delivery. Built at UFJF for Juiz de Fora.<br>
      <a href="https://doajf-app.vercel.app/">View the app</a>
    </td>
  </tr>
</table>

<details>
<summary><strong>Contributions and languages</strong></summary>

Most of my professional work is private. The language chart reflects code in selected public repositories.

<img src="https://raw.githubusercontent.com/DanielPortes/DanielPortes/refs/heads/main/assets/snake.svg" width="100%" alt="Animated contribution calendar for the last 12 months">
<img src="https://raw.githubusercontent.com/DanielPortes/DanielPortes/refs/heads/main/assets/stats.svg" width="100%" alt="Contribution count and language distribution across selected public repositories">

</details>
