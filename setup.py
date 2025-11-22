#!/usr/bin/env python3
"""
Isan Traditional Music MIR Dataset - Setup Script

This script sets up the complete development environment for the
Isan Traditional Music MIR Dataset project.
"""

import os
import sys
import subprocess
import json
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DatasetSetup:
    def __init__(self, base_path=None):
        self.base_path = base_path or os.path.dirname(os.path.abspath(__file__))
        self.project_name = "isan-music-mir-dataset"
        
    def check_python_version(self):
        """Check if Python version is compatible."""
        logger.info("Checking Python version...")
        
        if sys.version_info < (3, 9):
            logger.error("Python 3.9+ is required")
            return False
        
        logger.info(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
        return True
    
    def create_directory_structure(self):
        """Create the project directory structure."""
        logger.info("Creating directory structure...")
        
        directories = [
            "data/raw/phin",
            "data/raw/khaen", 
            "data/raw/ensemble",
            "data/processed/phin",
            "data/processed/khaen",
            "data/processed/ensemble",
            "data/features/phin",
            "data/features/khaen",
            "data/features/ensemble",
            "data/augmented",
            "data/splits/train",
            "data/splits/val",
            "data/splits/test",
            "metadata",
            "annotations",
            "dags",
            "scripts/download",
            "scripts/validation",
            "scripts/normalization",
            "scripts/feature_extraction",
            "scripts/augmentation",
            "scripts/annotation",
            "models/baseline",
            "models/checkpoints",
            "notebooks",
            "docs",
            "tests",
            "logs",
            "dashboard",
            "weekly_plans"
        ]
        
        for directory in directories:
            full_path = os.path.join(self.base_path, directory)
            os.makedirs(full_path, exist_ok=True)
            logger.info(f"✓ Created: {directory}")
        
        return True
    
    def install_dependencies(self):
        """Install required Python packages."""
        logger.info("Installing dependencies...")
        
        requirements_file = os.path.join(self.base_path, "requirements.txt")
        
        if not os.path.exists(requirements_file):
            logger.error(f"Requirements file not found: {requirements_file}")
            return False
        
        try:
            # Upgrade pip first
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
            
            # Install requirements
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                "-r", requirements_file,
                "--no-cache-dir"
            ])
            
            logger.info("✓ Dependencies installed successfully")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to install dependencies: {e}")
            return False
    
    def setup_airflow(self):
        """Set up Apache Airflow."""
        logger.info("Setting up Apache Airflow...")
        
        try:
            # Initialize Airflow database
            subprocess.check_call(["airflow", "db", "init"])
            
            # Create admin user
            subprocess.check_call([
                "airflow", "users", "create",
                "--username", "admin",
                "--firstname", "Admin",
                "--lastname", "User", 
                "--role", "Admin",
                "--email", "admin@example.com"
            ])
            
            logger.info("✓ Airflow setup completed")
            logger.info("✓ Admin user created: admin/admin")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to setup Airflow: {e}")
            return False
    
    def create_config_file(self):
        """Create project configuration file."""
        logger.info("Creating configuration file...")
        
        config = {
            "project": {
                "name": self.project_name,
                "version": "1.0.0-alpha",
                "description": "High-quality Music Information Retrieval Dataset for Isan Traditional Music"
            },
            "audio": {
                "sample_rate": 22050,
                "bit_depth": 16,
                "channels": 1,
                "format": "wav",
                "loudness_lufs": -23.0,
                "min_snr": 30.0
            },
            "dataset": {
                "total_clips": 5000,
                "phin_clips": 2500,
                "khaen_clips": 2000,
                "ensemble_clips": 500,
                "min_duration": 3.0,
                "max_duration": 60.0
            },
            "paths": {
                "base_path": self.base_path,
                "data_path": os.path.join(self.base_path, "data"),
                "metadata_path": os.path.join(self.base_path, "metadata"),
                "models_path": os.path.join(self.base_path, "models"),
                "logs_path": os.path.join(self.base_path, "logs")
            },
            "airflow": {
                "dags_path": os.path.join(self.base_path, "dags"),
                "logs_path": os.path.join(self.base_path, "logs"),
                "web_server_port": 8080
            }
        }
        
        config_file = os.path.join(self.base_path, "config.yaml")
        
        try:
            import yaml
            with open(config_file, 'w') as f:
                yaml.dump(config, f, default_flow_style=False, indent=2)
            logger.info(f"✓ Configuration saved to config.yaml")
            return True
        except ImportError:
            # Fallback to JSON if PyYAML not available
            config_file = os.path.join(self.base_path, "config.json")
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info(f"✓ Configuration saved to config.json (YAML not available)")
            return True
        except Exception as e:
            logger.error(f"Failed to create config file: {e}")
            return False
    
    def create_gitignore(self):
        """Create .gitignore file."""
        logger.info("Creating .gitignore file...")
        
        gitignore_content = """
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual environments
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Data files (large files)
data/raw/
data/processed/
data/features/
data/augmented/
data/splits/
*.wav
*.flac
*.mp3
*.m4a
*.npy
*.h5
*.hdf5

# Airflow
airflow.cfg
airflow.db
logs/
*.pid
*.log

# Models
models/checkpoints/*.pth
models/checkpoints/*.pt
*.pkl
*.joblib

# Temporary files
*.tmp
*.temp
.DS_Store
Thumbs.db

# Configuration (sensitive)
config_local.yaml
.env
*.env

# Jupyter
.ipynb_checkpoints/

# Testing
.coverage
.pytest_cache/
htmlcov/

# Documentation
docs/_build/
"""
        
        gitignore_file = os.path.join(self.base_path, ".gitignore")
        
        try:
            with open(gitignore_file, 'w') as f:
                f.write(gitignore_content.strip())
            logger.info("✓ .gitignore file created")
            return True
        except Exception as e:
            logger.error(f"Failed to create .gitignore: {e}")
            return False
    
    def initialize_git(self):
        """Initialize git repository."""
        logger.info("Initializing git repository...")
        
        try:
            subprocess.check_call(["git", "init"], cwd=self.base_path)
            subprocess.check_call(["git", "add", "."], cwd=self.base_path)
            subprocess.check_call(["git", "commit", "-m", "Initial commit"], cwd=self.base_path)
            
            logger.info("✓ Git repository initialized")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to initialize git: {e}")
            return False
    
    def run_setup(self):
        """Run the complete setup process."""
        logger.info(f"Starting setup for {self.project_name}")
        logger.info(f"Base path: {self.base_path}")
        
        # Check Python version
        if not self.check_python_version():
            return False
        
        # Create directory structure
        if not self.create_directory_structure():
            return False
        
        # Install dependencies
        if not self.install_dependencies():
            logger.warning("Dependency installation failed, but continuing...")
        
        # Setup Airflow
        if not self.setup_airflow():
            logger.warning("Airflow setup failed, but continuing...")
        
        # Create config file
        if not self.create_config_file():
            return False
        
        # Create gitignore
        if not self.create_gitignore():
            return False
        
        # Initialize git
        if not self.initialize_git():
            logger.warning("Git initialization failed, but continuing...")
        
        logger.info("✅ Setup completed successfully!")
        
        # Print next steps
        self.print_next_steps()
        
        return True
    
    def print_next_steps(self):
        """Print next steps for the user."""
        print("\n" + "="*60)
        print("🎵 ISAN TRADITIONAL MUSIC MIR DATASET")
        print("="*60)
        print("✅ Setup completed successfully!")
        print(f"📁 Project directory: {self.base_path}")
        print("\n🚀 Next steps:")
        print("1. Start Airflow webserver:")
        print("   airflow webserver --port 8080")
        print("\n2. Start Airflow scheduler (in another terminal):")
        print("   airflow scheduler")
        print("\n3. Access the dashboard:")
        print("   http://localhost:8080 (admin/admin)")
        print("\n4. Run the progress dashboard:")
        print("   streamlit run dashboard/progress_dashboard.py")
        print("\n5. Trigger the data pipeline:")
        print("   airflow dags trigger isan_music_dataset_pipeline")
        print("\n6. Monitor progress:")
        print("   Check the dashboard and logs/ directory")
        print("\n📚 Documentation:")
        print("   - README.md: Project overview")
        print("   - roadmap.md: Detailed implementation plan")
        print("   - weekly_plans/: Weekly implementation details")
        print("="*60)

def main():
    """Main entry point."""
    setup = DatasetSetup()
    success = setup.run_setup()
    
    if not success:
        logger.error("Setup failed. Please check the logs above.")
        sys.exit(1)
    else:
        logger.info("Setup completed successfully!")

if __name__ == "__main__":
    main()