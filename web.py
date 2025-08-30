from flask import Flask, jsonify, render_template_string
import sqlite3, os, time


DB_PATH = os.path.join(os.path.dirname(__file__), "data.db")
app = Flask(__name__)


HTML = """
<!doctype html><html><head>
<meta charset = "utf-8"><title>Env Monitor </title>
<script src = "https://cdn.jsdelivr.net/npm/chart.js"></script><!-- load chart library -->
<style>body {font-family:Arial;margin:20px}canvas{max-width:100%}</style>
</head><body>

<h1>Environmental Monitor </h1>

<canvas id = "chart" height = "110"> </canvas>
<script>

// fetch sensor data from API
async function fetchData(){const r=await fetch ('/api/data');return await r.json();}

// build start
function buildChart(labels,t,h){
	const ctx = document.getElementbyId('chart').getContext('2d');
	return new Chart(ctx, {type:'line', data:{labels:labels,dataset:[
		{label:'Temp (*C)',data:t},
		{label:'Humidity (%)', data:h}]},
		options:{responsive:true, animation:false}});
}


let chart:
async function refersh() {
	const d = await fetchData();
	const labels = d.map( x => new Date(x.ts*1000).toLocaleTimeString());
	const t = d.map(x => x.temp), h = d.map( x => x.hum);
	if(!chart) chart = buildChart(labels,t,h);
	else{chart.data.labels = labels;
	     chart.data.datasets[0].data = t;
	     chart.data.datasets[1].data = h;
	     chart.update();}

}

refresh(); setInterval(refresh,5000);
</script></body></html>
"""

@app.get("/")


def index():
	return render_template_string(HTML)


@app.get("/api/data")

def api_data():
	since = int(time.time()) - 3600
	con = sqlite3.connect(DB_PATH); cur = con.cursor()
	cur.execute("SELECT ts,temp,hum FROM readings WHERE ts>=? ORDER BY ts", (since,))
	rows = cur.fetchall(); con.close()
	return jsonify ([{"ts":r[0], "temp":r[1], "hum":r[2]} for r in rows])

if __name__ == "__main__":
	app.run(host ="0.0.0.0", port = 5000)
