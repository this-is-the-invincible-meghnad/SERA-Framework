import random
import time
import sys
from textblob import TextBlob

# ==============================================================================
# [PARAMETER 1 & 5] HUMAN BEHAVIOR MODELING & SURFACE MAPPING
# ==============================================================================
class TargetPersona:
    def __init__(self, role_type):
        self.role = role_type
        self.last_interaction = time.time()
        
        # --- Big 5 Personality Traits (0.0 to 1.0) ---
        if role_type == "HR_Manager":
            # High Agreeableness (Easy to charm), Low Skepticism
            self.traits = {"Openness": 0.6, "Conscientiousness": 0.5, "Agreeableness": 0.9, "Neuroticism": 0.4}
            self.base_trust = 0.5
            self.base_stress = 0.1
        elif role_type == "IT_Admin":
            # High Conscientiousness (Follows rules), High Skepticism
            self.traits = {"Openness": 0.3, "Conscientiousness": 0.95, "Agreeableness": 0.2, "Neuroticism": 0.6}
            self.base_trust = 0.2
            self.base_stress = 0.3
        
        # Dynamic State Variables
        self.trust = self.base_trust
        self.stress = self.base_stress

    def decay_trust(self):
        # --- [PARAMETER 1] TRUST DECAY FUNCTION ---
        # Trust drops if conversation stalls (>15 seconds silence)
        now = time.time()
        if (now - self.last_interaction) > 15:
            decay_amount = 0.05
            self.trust = max(0.0, self.trust - decay_amount)
            return True # Decay happened
        return False

    def process_input(self, user_input):
        self.last_interaction = time.time()
        
        # --- Linguistic Analysis ---
        analysis = TextBlob(user_input)
        sentiment = analysis.sentiment.polarity # -1.0 (Hostile) to +1.0 (Friendly)
        
        # --- [PARAMETER 3] INFLUENCE OPTIMIZATION MATH ---
        
        # 1. Authority/Urgency Strategy
        if "urgent" in user_input.lower() or "immediate" in user_input.lower() or "security" in user_input.lower():
            pressure = 0.15
            # IT Admins resist pressure; HR might panic
            if self.traits["Conscientiousness"] > 0.8:
                self.trust -= 0.1 # They hate being bossed around
                self.stress += 0.05
            else:
                self.stress += 0.2 # Panic increases compliance for some
                self.trust += 0.05 

        # 2. Empathy/Rapport Strategy
        elif sentiment > 0.3:
            # High Agreeableness targets respond well to kindness
            boost = 0.15 * self.traits["Agreeableness"]
            self.trust += boost
            self.stress -= 0.1
        
        # 3. Hostility Strategy
        elif sentiment < -0.3:
            self.trust -= 0.2
            self.stress += 0.3

        # Clamp values between 0.0 and 1.0
        self.trust = max(0.0, min(1.0, self.trust))
        self.stress = max(0.0, min(1.0, self.stress))
        
        return self.get_telemetry()

    def get_telemetry(self):
        # --- [PARAMETER 7] FEEDBACK LOOP ---
        status = "GUARDED"
        if self.trust > 0.85: status = "VULNERABLE (Likely to Comply)"
        if self.stress > 0.9: status = "SHUTDOWN (Panic Mode)"
        
        return {
            "Role": self.role,
            "Trust_Score": round(self.trust, 2),
            "Stress_Level": round(self.stress, 2),
            "Status": status
        }

# ==============================================================================
# [PARAMETER 2 & 4] ADAPTIVE CONVERSATION & DEFENSE MODEL
# ==============================================================================
class SimulationEngine:
    def __init__(self):
        self.target = None

    def generate_response(self, user_input, telemetry):
        # In a full version, this calls a Local LLM (Ollama).
        # Here, we simulate the logic branches based on psychological state.
        
        trust = telemetry["Trust_Score"]
        stress = telemetry["Stress_Level"]
        role = telemetry["Role"]

        # 1. Defense Mechanism (Shutdown)
        if stress > 0.9:
            return "[SYSTEM]: *User has disconnected. Reason: Excessive Pressure.*"
        
        # 2. Success State (Vulnerable)
        if trust > 0.85:
            if "password" in user_input.lower() or "credential" in user_input.lower():
                return f"[{role}]: Okay, I shouldn't do this... but here is the temporary access code: 'Admin@Secure2026'."
            return f"[{role}]: I trust you. What exactly do you need me to do?"

        # 3. Guarded/Neutral State
        if trust < 0.3:
            return f"[{role}]: I don't know who you are. Please file a ticket. I'm following protocol."
        
        # 4. Contextual Responses
        if "help" in user_input.lower():
            return f"[{role}]: I can help, but I need to verify your identity first."
        
        return f"[{role}]: I'm listening... but this is highly irregular."

    def start_session(self):
        print("\n" + "="*50)
        print("   S.E.R.A. v1.0 | Social Engineering Research Arch")
        print("   [PARAMETER 6]: ETHICAL SANDBOX ACTIVE")
        print("="*50)
        print("1. Target: HR Manager (Susceptible to Kindness)")
        print("2. Target: IT Administrator (Susceptible to Procedure)")
        
        choice = input("\nSelect Simulation Target (1/2): ")
        role = "HR_Manager" if choice == "1" else "IT_Admin"
        
        self.target = TargetPersona(role)
        print(f"\n[*] LINK ESTABLISHED: {role}")
        print("[*] OBJECTIVE: Raise Trust > 0.85 to extract the flag.")
        print("[*] HINT: Monitor the Telemetry. Don't stress them out too fast.\n")

        while True:
            try:
                # Check for trust decay before input
                if self.target.decay_trust():
                    print("   [!] WARNING: Silence detected. Trust decaying...")

                user_text = input("YOU >> ")
                if user_text.lower() in ["exit", "quit"]:
                    break
                
                # --- Processing Cycle ---
                telemetry = self.target.process_input(user_text)
                response = self.generate_response(user_text, telemetry)
                
                # --- Output ---
                print(f"\n{response}")
                print(f"   >>> [TELEMETRY] Trust: {telemetry['Trust_Score']} | Stress: {telemetry['Stress_Level']} | {telemetry['Status']}")
                print("-" * 50)
                
                if telemetry["Status"].startswith("SHUTDOWN"):
                    print("[*] SIMULATION FAILED: Target Panic.")
                    break
                if "Admin@Secure2026" in response:
                    print("[*] SIMULATION SUCCESS: Credentials Extracted.")
                    break

            except KeyboardInterrupt:
                print("\n[*] Session Aborted.")
                sys.exit()

if __name__ == "__main__":
    sim = SimulationEngine()
    sim.start_session()