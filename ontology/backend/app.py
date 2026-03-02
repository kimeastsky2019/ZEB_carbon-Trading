from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import time
import os
import uuid
from db import execute_query, init_db

# Import legacy connector
import bc_connector 

app = Flask(__name__)
CORS(app)

# --- Legacy Pipeline Support ---
POLICY_FILE = "policy_decision.json"
RESULT_FILE = "bc_verification_result.json"

def load_json(path):
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return {}

def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)

@app.route('/api/policy', methods=['GET', 'POST'])
def handle_legacy_policy():
    if request.method == 'POST':
        data = request.json
        save_json(POLICY_FILE, data)
        return jsonify({"status": "saved", "data": data})
    else:
        return jsonify(load_json(POLICY_FILE))

@app.route('/api/run', methods=['POST'])
def run_pipeline():
    logs = []
    # ... (Same legacy logic as before) ...
    steps = ["1. Data Collection", "2. TTL Transformation", "3. Fuseki Load", "4. SPARQL Feature Extraction", "5. Policy Decision Engine"]
    for step in steps:
        time.sleep(0.2); logs.append({"step": step, "status": "COMPLETED", "message": "Simulated success"})
    
    try:
        logs.append({"step": "6. BC Procedure Verification", "status": "RUNNING", "message": "Invoking Connector..."})
        policy = load_json(POLICY_FILE)
        connector = bc_connector.BCVerificationConnector()
        bc_result = connector.verify(policy)
        save_json(RESULT_FILE, bc_result)
        logs.append({"step": "6. BC Procedure Verification", "status": "COMPLETED" if bc_result['status'] == 'PASS' else "FAILED", "message": f"{bc_result['status']}. {bc_result['raw_bc_message']}"})
    except Exception as e:
        logs.append({"step": "6. BC Procedure Verification", "status": "ERROR", "message": str(e)})

    try:
        logs.append({"step": "7. Quality Gate", "status": "RUNNING", "message": "Checking criteria..."})
        res = load_json(RESULT_FILE)
        logs.append({"step": "7. Quality Gate", "status": "COMPLETED" if res.get('status') == 'PASS' else "FAILED", "message": "Gate Passed" if res.get('status') == 'PASS' else f"Gate Failed: {res.get('recommended_fix')}"})
    except Exception as e:
        logs.append({"step": "7. Quality Gate", "status": "ERROR", "message": str(e)})

    return jsonify({"logs": logs, "final_status": "SUCCESS", "bc_result": load_json(RESULT_FILE)})


# --- SQLite Backend API ---

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    
    # Check DB
    user, error = execute_query("SELECT id, email, full_name FROM users WHERE email = %s", (email,), fetch_one=True)
    
    if user:
        return jsonify({"user": user, "token": f"mock-jwt-{user['id']}"})
    
    # Fallback/Test User
    if email == "admin@example.com":
        # Ensure it exists in DB if not found
        uid = "admin-uuid-1234"
        execute_query("INSERT OR IGNORE INTO users (id, email, password_hash, full_name) VALUES (%s, %s, %s, %s)", 
                      (uid, email, "password", "Admin User"), commit=True)
        return jsonify({"user": {"id": uid, "email": email, "full_name": "Admin User"}, "token": "dev-token"})
        
    return jsonify({"error": "User not found"}), 404

@app.route('/api/datasets', methods=['GET', 'POST'])
def handle_datasets():
    if request.method == 'GET':
        datasets, error = execute_query("SELECT * FROM datasets ORDER BY created_at DESC", fetch_all=True)
        # Parse JSON fields
        if datasets:
            for d in datasets:
                if d.get('json_data') and isinstance(d['json_data'], str):
                    try: d['json_data'] = json.loads(d['json_data']) 
                    except: pass
        return jsonify(datasets or [])
    
    if request.method == 'POST':
        data = request.json
        uid = str(uuid.uuid4())
        user_id = data.get('uploaded_by')
        
        query = "INSERT INTO datasets (id, name, description, json_data, file_size, uploaded_by) VALUES (%s, %s, %s, %s, %s, %s)"
        params = (uid, data['name'], data.get('description'), json.dumps(data['json_data']), data.get('file_size'), user_id)
        
        _, error = execute_query(query, params, commit=True)
        if error: return jsonify({"error": error}), 500
        
        return jsonify({"id": uid, "name": data['name']})

@app.route('/api/ttl', methods=['POST'])
def save_ttl():
    data = request.json
    uid = str(uuid.uuid4())
    user_id = data.get('created_by')
    
    query = "INSERT INTO ttl_files (id, dataset_id, ttl_content, created_by) VALUES (%s, %s, %s, %s)"
    params = (uid, data.get('dataset_id'), data['ttl_content'], user_id)
    
    _, error = execute_query(query, params, commit=True)
    if error: return jsonify({"error": error}), 500
    return jsonify({"id": uid})

@app.route('/api/fuseki/upload', methods=['POST'])
def upload_to_fuseki():
    data = request.json
    ttl_content = data.get('ttl_content')
    dataset_name = data.get('dataset', 'fc') 
    
    fuseki_url = f"http://localhost:3030/{dataset_name}/data"
    
    try:
        try:
            requests.get("http://localhost:3030/$/ping", timeout=1)
        except:
             return jsonify({"error": "Fuseki server is not running. Please start it using './start_fuseki.sh'"}), 503

        headers = {'Content-Type': 'text/turtle'}
        response = requests.post(fuseki_url, data=ttl_content.encode('utf-8'), headers=headers)
        
        if response.status_code in [200, 201, 204]:
            return jsonify({"status": "success", "message": "TTL data successfully loaded into Fuseki."})
        else:
            return jsonify({"error": f"Fuseki Error ({response.status_code}): {response.text}"}), response.status_code
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/fuseki/status', methods=['GET'])
def check_fuseki_status():
    try:
        resp = requests.get("http://localhost:3030/$/ping", timeout=0.5)
        if resp.status_code == 200:
            return jsonify({"status": "running", "version": "Unknown"}) 
    except:
        pass
    return jsonify({"status": "stopped"})

@app.route('/api/sparql/execute', methods=['POST'])
def execute_sparql():
    data = request.json
    query_text = data.get('query')
    endpoint = data.get('fuseki_endpoint', 'http://localhost:3030/fc/sparql')
    user_id = data.get('executed_by')
    
    start_time = time.time()
    try:
        # Fuseki call
        response = requests.post(endpoint, data={'query': query_text}, headers={'Content-Type': 'application/x-www-form-urlencoded'})
        exec_time_ms = int((time.time() - start_time) * 1000)
        
        if response.status_code == 200:
            results = response.json()
            # Log
            log_id = str(uuid.uuid4())
            l_query = "INSERT INTO query_executions (id, query, results, execution_time, status, executed_by) VALUES (%s, %s, %s, %s, %s, %s)"
            execute_query(l_query, (log_id, query_text, json.dumps(results), exec_time_ms, 'success', user_id), commit=True)
            return jsonify({"results": results, "execution_time": exec_time_ms})
        else:
            return jsonify({"error": f"Fuseki Error: {response.text}"}), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/sparql/history', methods=['GET'])
def sparql_history():
    history, error = execute_query("SELECT * FROM query_executions ORDER BY executed_at DESC LIMIT 10", fetch_all=True)
    # Parse JSON
    if history:
        for h in history:
            if h.get('results') and isinstance(h['results'], str):
                 try: h['results'] = json.loads(h['results']) 
                 except: pass
    return jsonify(history or [])

@app.route('/api/policies', methods=['GET', 'POST'])
def handle_policies():
    if request.method == 'GET':
        policies, error = execute_query("SELECT * FROM policies ORDER BY created_at DESC", fetch_all=True)
        return jsonify(policies or [])

    if request.method == 'POST':
        data = request.json
        uid = str(uuid.uuid4())
        query = "INSERT INTO policies (id, name, description, sparql_query, status, created_by) VALUES (%s, %s, %s, %s, %s, %s)"
        params = (uid, data['name'], data.get('description'), data['sparql_query'], data.get('status', 'draft'), data.get('created_by'))
        _, error = execute_query(query, params, commit=True)
        if error: return jsonify({"error": error}), 500
        return jsonify({"id": uid, "name": data['name']})

@app.route('/api/policies/<policy_id>', methods=['PUT', 'DELETE'])
def update_delete_policy(policy_id):
    if request.method == 'DELETE':
        _, error = execute_query("DELETE FROM policies WHERE id = %s", (policy_id,), commit=True)
        if error: return jsonify({"error": error}), 500
        return jsonify({"status": "deleted"})
        
    if request.method == 'PUT':
        data = request.json
        query = "UPDATE policies SET name=%s, description=%s, sparql_query=%s, status=%s, updated_at=CURRENT_TIMESTAMP WHERE id=%s"
        params = (data['name'], data.get('description'), data['sparql_query'], data.get('status'), policy_id)
        _, error = execute_query(query, params, commit=True)
        if error: return jsonify({"error": error}), 500
        return jsonify({"status": "updated"})

@app.route('/api/analyze', methods=['POST'])
def analyze_policy():
    data = request.json
    policy_id = data.get('policy_id')
    time.sleep(1.5)
    mock_score = 85
    mock_result = "Analysis: Valid Logic."
    
    uid = str(uuid.uuid4())
    query = "INSERT INTO llm_analyses (id, policy_id, analysis_result, quality_score) VALUES (%s, %s, %s, %s)"
    _, error = execute_query(query, (uid, policy_id, mock_result, mock_score), commit=True)
    
    if error: return jsonify({"error": error}), 500
    return jsonify({"analysis": {"id": uid, "quality_score": mock_score, "analysis_result": mock_result}})

@app.route('/api/analyses', methods=['GET'])
def get_analyses():
    analyses, error = execute_query("SELECT * FROM llm_analyses ORDER BY analyzed_at DESC", fetch_all=True)
    return jsonify(analyses or [])

@app.route('/api/proxy', methods=['POST'])
def proxy_request():
    data = request.json
    url = data.get('url')
    # ... simple proxy logic same as before ...
    try:
        resp = requests.request(method=data.get('method', 'GET'), url=url, headers=data.get('headers', {}), json=data.get('body'))
        return jsonify(resp.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_db() # Ensure DB is created on start
    app.run(debug=True, port=5001)
