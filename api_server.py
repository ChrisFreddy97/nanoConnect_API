from flask import Flask, request, jsonify
from flask_supabase import Supabase
import os
from datetime import datetime
import logging

app = Flask(__name__)

# Configuration Supabase (à mettre dans les variables d'environnement pour la sécurité)
app.config['SUPABASE_URL'] = 'https://votre-projet.supabase.co'
app.config['SUPABASE_KEY'] = 'votre-supabase-anon-key'
supabase = Supabase(app)

# Configuration des logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200

@app.route('/api/rs', methods=['POST'])
def receive_rs():
    """Endpoint pour recevoir les rapports RS - avec sauvegarde dans Supabase"""
    try:
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 415
        
        data = request.json
        
        if not data:
            return jsonify({"error": "Empty JSON body"}), 400
        
        # Préparer les données pour Supabase
        record = {
            "nr_number": data.get("nr_number", ""),
            "period": data.get("period", ""),
            "max_daily_energy": data.get("max_daily_energy", ""),
            "avg_voltage": data.get("avg_voltage", ""),
            "clients": data.get("clients", []),
            "created_at": datetime.now().isoformat()
        }
        
        # Insérer dans Supabase
        response = supabase.client.from_('rapports_rs').insert(record).execute()
        
        logger.info(f"Rapport sauvegardé dans Supabase : {data.get('nr_number')}")
        
        return jsonify({
            "status": "ok",
            "message": "Rapport reçu et sauvegardé dans Supabase",
            "id": response.data[0]['id'] if response.data else None
        }), 200
        
    except Exception as e:
        logger.error(f"Erreur: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/rs', methods=['GET'])
def get_reports():
    """Récupérer tous les rapports depuis Supabase"""
    try:
        response = supabase.client.from_('rapports_rs').select('*').order('created_at', desc=True).execute()
        return jsonify(response.data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/rs/<int:report_id>', methods=['GET'])
def get_report_by_id(report_id):
    """Récupérer un rapport spécifique"""
    try:
        response = supabase.client.from_('rapports_rs').select('*').eq('id', report_id).execute()
        if response.data:
            return jsonify(response.data[0]), 200
        return jsonify({"error": "Rapport non trouvé"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    PORT = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=PORT, debug=True)