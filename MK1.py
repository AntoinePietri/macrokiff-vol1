import streamlit as st
import pandas as pd
import requests
import os

st.set_page_config(page_title="MacroKiff - Vol 1", layout="centered")

st.title("MacroKiff - Volume 1 : Politique budgétaire")

# Initialisation des compteurs
if 'essais' not in st.session_state:
    st.session_state.essais = 0
if 'choix_final_valide' not in st.session_state:
    st.session_state.choix_final_valide = False

nom_etudiant = st.text_input("Avant de commencer, veuillez entrer votre Prénom et Nom :")

if nom_etudiant:
    st.write(f"Bienvenue **{nom_etudiant}**. Consigne : maximiser Y en gardant un déficit budgétaire inférieur à 2% (SB/Y >= -0.02).")
    
    g0 = st.number_input("Niveau de dépenses publiques (G0) [0 - 100]", min_value=0.0, max_value=100.0, value=0.0)
    t0 = st.number_input("Niveau d'impôt forfaitaire (T0) [0 - 100]", min_value=0.0, max_value=100.0, value=0.0)
    t_prop = st.number_input("Taux d'impôt proportionnel (t) [0 - 1]", min_value=0.0, max_value=1.0, value=0.0, step=0.01)

    def calculer_equilibre(g, t_forfaitaire, t_proportionnel):
        denominateur = 0.8 - (27/35) * (1 - t_proportionnel)
        revenu_y = (g + 30 - 0.84 * t_forfaitaire) / denominateur
        solde_b = t_forfaitaire + t_proportionnel * revenu_y - g
        return revenu_y, solde_b

    if not st.session_state.choix_final_valide:
        if st.session_state.essais < 3:
            if st.button(f"Faire une simulation (Essai {st.session_state.essais + 1}/3)"):
                y_eq, sb = calculer_equilibre(g0, t0, t_prop)
                ratio_sb = (sb / y_eq) * 100 if y_eq != 0 else 0
                st.info(f"**Résultat de la simulation :**\n- Revenu (Y) : {y_eq:.2f}\n- Solde budgétaire : {sb:.2f} ({ratio_sb:.2f}%)")
                st.session_state.essais += 1
        else:
            st.warning("Vous avez épuisé vos 3 simulations. Il est temps de valider votre choix final.")

        st.markdown("---")
        st.subheader("Décision finale")
        
        if st.button("Valider mon CHOIX FINAL"):
            y_eq, sb = calculer_equilibre(g0, t0, t_prop)
            ratio_sb = (sb / y_eq) if y_eq != 0 else 0
            
            # --- CONFIGURATION GOOGLE FORM ---
            # 1. Remplace bien 'viewform' par 'formResponse' à la fin de l'URL
            # 2. Vérifie tes 'entry.XXXX' avec la méthode du lien pré-rempli
            
            url_formulaire = "https://docs.google.com/forms/d/e/1FAIpQLSfGFLUYqxD9yfMwTNh9Rwj_xXQNeSpWz6MM8H13IePuxs24ww/formResponse"
            
            # Dictionnaire des données (Vérifie bien tes IDs ici !)
            donnees_formulaire = {
                "entry.1580998225": nom_etudiant,
                "entry.464635671": str(g0),
                "entry.1389787562": str(t0),
                "entry.1281490286": str(t_prop),
                "entry.501647593": str(round(y_eq, 2)), # Arrondi pour éviter les erreurs de format
                "entry.1589861653": str(round(sb, 2)),
                "entry.2077068942": str(round(ratio_sb, 4))
            }
            
            try:
                response = requests.post(url_formulaire, data=donnees_formulaire)
                
                # On vérifie si Google a accepté la réponse (Code 200)
                if response.status_code == 200:
                    st.success("Choix final enregistré ! Tu découvriras ton résultat, et ton classement en cours !")
                    st.session_state.choix_final_valide = True
                else:
                    st.error(f"Erreur lors de l'envoi (Code {response.status_code}). Vérifiez les IDs du formulaire.")
                    # Utile pour le debug : affiche ce que Google répond (souvent du HTML)
                    st.write(response.text) 
                    
            except Exception as e:
                st.error(f"Erreur de connexion : {e}")
                
    else:
        st.success("Votre participation a bien été enregistrée. Merci !")