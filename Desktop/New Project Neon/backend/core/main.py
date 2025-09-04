# Import necessary libraries
import requests
import os
from core_agent.agent import OpenRouterAgent  # Import the agent from the backend folder
from gui.gui import run_gui  # Import the GUI module
import sys  # For system operations
import subprocess  # For running external processes

def show_menu():
    """Display the main menu for choosing interface"""
    print("=" * 50)
    print("🤖 NEON CHATBOT - Choose Your Interface")
    print("=" * 50)
    print("1. 🖥️  Desktop GUI (Tkinter)")
    print("2. 🌐 Web Interface (Browser)")
    print("3. 🔧 Run Both Servers Manually")
    print("4. 📖 Show Web Interface Documentation")
    print("5. 🗄️  Initialize Database Tables")
    print("6. ❌ Exit")
    print("=" * 50)

def run_web_interface():
    """Launch the web interface using the Python launcher"""
    try:
        print("🚀 Starting web interface...")
        subprocess.run([sys.executable, "run_web_servers.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting web interface: {e}")
        print("Make sure all dependencies are installed.")
    except KeyboardInterrupt:
        print("\n🛑 Web interface stopped.")

def show_documentation():
    """Display web interface documentation"""
    try:
        with open("WEB_INTERFACE_README.md", "r", encoding="utf-8") as f:
            content = f.read()
            print(content)
    except FileNotFoundError:
        print("❌ Documentation file not found!")
        print("Make sure WEB_INTERFACE_README.md exists in the current directory.")
    except Exception as e:
        print(f"❌ Error reading documentation: {e}")

def initialize_database():
    """Initialize database tables automatically"""
    try:
        print("🗄️  Starting database initialization...")
        from database.auto_db_init import initialize_database_on_startup
        success = initialize_database_on_startup()
        if success:
            print("✅ Database initialization completed successfully!")
        else:
            print("❌ Database initialization failed!")
        input("Press Enter to return to menu...")
    except ImportError:
        print("❌ Auto database initializer not found!")
        print("Make sure auto_db_init.py exists in the agents folder.")
        input("Press Enter to return to menu...")
    except Exception as e:
        print(f"❌ Error during database initialization: {e}")
        input("Press Enter to return to menu...")

def main():
    """Main application entry point"""
    while True:
        show_menu()
        try:
            choice = input("Enter your choice (1-6): ").strip()

            if choice == "1":
                print("🖥️  Starting Desktop GUI...")
                run_gui()
                break  # Exit after GUI closes

            elif choice == "2":
                print("🌐 Starting Web Interface...")
                run_web_interface()
                break

            elif choice == "3":
                print("🔧 Manual server instructions:")
                print("Terminal 1 - Backend: python agents/api.py")
                print("Terminal 2 - Frontend: cd frontend && npm start")
                print("Then open http://localhost:3000 in your browser")
                input("Press Enter to return to menu...")
                continue

            elif choice == "4":
                show_documentation()
                input("\nPress Enter to return to menu...")
                continue

            elif choice == "5":
                initialize_database()
                continue

            elif choice == "6":
                print("👋 Goodbye!")
                sys.exit(0)

            else:
                print("❌ Invalid choice. Please enter 1-6.")
                input("Press Enter to continue...")
                continue

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            sys.exit(0)
        except Exception as e:
            print(f"❌ Error: {e}")
            input("Press Enter to continue...")

if __name__ == "__main__":
    main()
