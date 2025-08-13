# Password Vault

A secure, command-line password manager built in Python that encrypts and stores your passwords locally.

## Features

- 🔐 **Secure Encryption**: Uses Fernet (AES-128-CBC) encryption with SHA-256 key derivation
- 🛡️ **Master Password Protection**: All passwords are protected by a single master password
- 📁 **Local Storage**: Passwords are stored locally in a JSON file (`vault.json`)
- 🔄 **Fallback Encryption**: Includes XOR-based fallback encryption if cryptography library is unavailable
- 💻 **Simple CLI Interface**: Easy-to-use command-line interface
- 🔍 **Password Management**: Add, view, and delete passwords with site/app associations

## Installation

### Prerequisites

- Python 3.6 or higher
- `cryptography` library (recommended for production use)

### Setup

1. Clone or download the project files:
   ```bash
   git clone <repository-url>
   cd password-vault
   ```

2. Install the cryptography library (recommended):
   ```bash
   pip install cryptography
   ```

   **Note**: The application will work without this library but will use a less secure XOR-based encryption method.

## Usage

### First Run

1. Run the application:
   ```bash
   python vault.py
   ```

2. Set up your master password when prompted:
   ```
   No master password set. Let's create one.
   Set master password: 
   Confirm master password: 
   Master password set.
   ```

### Main Menu

The application provides a simple menu with the following options:

1. **Add password** - Store a new password entry
2. **View passwords** - Display all stored passwords
3. **Delete password** - Remove a password entry
4. **Exit** - Close the application

### Adding a Password

1. Select option `1` from the main menu
2. Enter the site/app name (e.g., "GitHub", "Gmail")
3. Enter the username/email
4. Enter the password (input will be hidden)

### Viewing Passwords

1. Select option `2` from the main menu
2. All stored passwords will be displayed in the format:
   ```
   1. Site/App | Username | Password
   ```

### Deleting a Password

1. Select option `3` from the main menu
2. Choose the index number of the password to delete
3. Confirm the deletion

## Security Features

### Encryption

- **Primary**: Fernet encryption (AES-128-CBC) with SHA-256 key derivation
- **Fallback**: XOR-based encryption with Blake2s keystream (educational purposes only)
- **Key Derivation**: SHA-256 hash of master password
- **Nonce**: Random nonce for each encryption operation

### Authentication

- Master password is hashed using SHA-256
- Maximum 3 failed login attempts before exit
- Password input is hidden using `getpass`

### Data Storage

- Passwords are stored in `vault.json` in encrypted format
- Only encrypted data is written to disk
- Master password hash is stored for authentication

## File Structure

```
password-vault/
├── vault.py          # Main application file
├── vault.json        # Encrypted password storage
└── README.md         # This file
```

## Security Considerations

⚠️ **Important Security Notes:**

1. **Master Password**: Never share or forget your master password. There is no recovery mechanism.
2. **File Security**: Keep your `vault.json` file secure and backed up.
3. **Environment**: Run on a trusted, secure machine.
4. **Fallback Encryption**: The XOR fallback is for educational purposes only and should not be used for sensitive data.
5. **No Cloud Sync**: This is a local-only solution. Consider additional backup strategies.

## Dependencies

- **Required**: `json`, `os`, `getpass`, `hashlib`, `base64`, `secrets` (built-in Python modules)
- **Recommended**: `cryptography` (for production-grade encryption)
- **Optional**: `typing` (for type hints)

## Installation of Dependencies

```bash
# Install cryptography for secure encryption
pip install cryptography

# Or install with requirements (if you create a requirements.txt)
pip install -r requirements.txt
```

## Troubleshooting

### "cryptography package not found" Warning

This warning appears when the `cryptography` library is not installed. The application will still work using the XOR fallback encryption, but this is not recommended for production use.

**Solution**: Install the cryptography library:
```bash
pip install cryptography
```

### "Too many failed attempts" Error

This occurs when you enter the wrong master password 3 times in a row.

**Solution**: Restart the application and try again with the correct password.

### File Permission Errors

If you encounter permission errors when reading/writing `vault.json`:

**Solution**: Ensure you have read/write permissions in the directory where the application is running.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve this password vault.

## License

This project is open source. Please ensure you understand the security implications before using it for sensitive data.

## Disclaimer

This password vault is provided as-is for educational and personal use. While it implements security best practices, users should evaluate their own security requirements and consider using established password managers for critical applications.
# password-vault
