function buildTree(processes, parent_pid = 0) {
    let html = '';
    processes.filter(p => p.parent_pid === parent_pid).forEach(proc => {
        html += `<li>${proc.name} (PID: ${proc.pid}, CPU: ${proc.cpu_usage}%, Mem: ${proc.memory_usage}%)`;
        let children = processes.filter(p => p.parent_pid === proc.pid);
        if (children.length) {
            html += "<ul>" + buildTree(processes, proc.pid) + "</ul>";
        }
        html += "</li>";
    });
    return html;
}

function fetchData() {
    let hostname = document.getElementById("hostname").value;
    fetch(`http://127.0.0.1:8000/api/process-data/latest/?hostname=${hostname}`)
        .then(res => res.json())
        .then(data => {
            document.getElementById("timestamp").innerText = `Last updated: ${data.last_updated}`;
            document.getElementById("processTree").innerHTML = buildTree(data.processes);
        })
        .catch(err => console.error(err));
}
