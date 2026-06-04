from flask import Flask, render_template, request, redirect, url_for, flash, session
import psycopg2
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'ifri_mentorlink_secret_key_provisoire'

# Configuration de la base de données
DB_HOST = "localhost"
DB_NAME = "ifri_mentorlink"
DB_USER = "postgres"
DB_PASS = "votre_mot_de_passe"

def get_db_connection():
    conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
    return conn

@app.route('/')
def index():
    # Si l'étudiant est connecté, on le redirige vers son profil
    if 'user_id' in session:
        return f"<h1>Bonjour {session['user_name']} !</h1><p>Tu es connecté. <a href='/logout'>Se déconnecter</a></p>"
    return "<h1>Bienvenue sur IFRI_MentorLink</h1><p><a href='/register'>S'inscrire</a> ou <a href='/login'>Se connecter</a></p>"

# =====================================================================
# ROUTE 1 : INSCRIPTION (REGISTER)
# =====================================================================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nom = request.form['nom']
        prenom = request.form['prenom']
        email = request.form['email']
        password = request.form['password']
        filiere = request.form['filiere']
        niveau = request.form['niveau']
        
        # Sécurité : Hachage du mot de passe
        hashed_password = generate_password_hash(password)
        
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            
            # Insertion dans la table utilisateurs
            cur.execute(
                """INSERT INTO utilisateurs (nom, prenom, email, mot_de_passe, filiere, niveau) 
                   VALUES (%s, %s, %s, %s, %s, %s);""",
                (nom, prenom, email, hashed_password, filiere, niveau)
            )
            
            conn.commit()
            cur.close()
            conn.close()
            
            return "<h3>🎉 Inscription réussie ! Tu peux maintenant te <a href='/login'>connecter</a>.</h3>"
            
        except psycopg2.IntegrityError:
            return "<h3>⚠️ Cet email est déjà utilisé par un autre étudiant de l'IFRI.</h3>"
        except Exception as e:
            return f"<h3>⚠️ Erreur : {e}</h3>"
    return render_template('register.html')
            
    # Si c'est une requête GET, on pourrait afficher un formulaire HTML de base pour le test
    return """
        <h2>Formulaire d'Inscription - IFRI_MentorLink</h2>
        <form method="POST">
            Nom: <input type="text" name="nom" required><br><br>
            Prénom: <input type="text" name="prenom" required><br><br>
            Email UAC: <input type="email" name="email" required><br><br>
            Mot de passe: <input type="password" name="password" required><br><br>
            Filière: 
            <select name="filiere">
                <option value="GL">GL</option><option value="IA">IA</option>
                <option value="IM">IM</option><option value="SE&IoT">SE&IoT</option>
                <option value="SI">SI</option>
            </select><br><br>
            Niveau: 
            <select name="niveau">
                <option value="Licence 1">Licence 1</option>
                <option value="Licence 2">Licence 2</option>
                <option value="Licence 3">Licence 3</option>
            </select><br><br>
            <button type="submit">S'inscrire</button>
        </form>
    """

# =====================================================================
# ROUTE 2 : CONNEXION (LOGIN)
# =====================================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Récupérer l'utilisateur par son email
        cur.execute("SELECT id_utilisateur, nom, prenom, mot_de_passe FROM utilisateurs WHERE email = %s;", (email,))
        user = cur.fetchone()
        
        cur.close()
        conn.close()
        
        if user:
            id_utilisateur, nom, prenom, password_hache_bd = user
            # Vérification sécurisée du mot de passe
            if check_password_hash(password_hache_bd, password):
                # Création de la session utilisateur
                session['user_id'] = id_utilisateur
                session['user_name'] = f"{prenom} {nom}"
                return redirect(url_for('index'))
                
        return "<h3>❌ Email ou mot de passe incorrect.</h3><p><a href='/login'>Réessayer</a></p>"
        
    return """
        <h2>Connexion - IFRI_MentorLink</h2>
        <form method="POST">
            Email: <input type="email" name="email" required><br><br>
            Mot de passe: <input type="password" name="password" required><br><br>
            <button type="submit">Se connecter</button>
        </form>
    """

# =====================================================================
# ROUTE 3 : DÉCONNEXION (LOGOUT)
# =====================================================================
@app.route('/logout')
def logout():
    session.clear() # Efface les données de session
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)