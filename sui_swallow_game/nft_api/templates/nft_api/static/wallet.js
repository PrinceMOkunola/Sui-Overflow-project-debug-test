// nft_api/static/wallet.js

let selectedWalletInstance = null;

// 1. Listen for the official cross-wallet registration event on the window object
window.addEventListener('wallet-standard:register-wallet', (event) => {
    const registeredWallet = event.detail;
    
    // Check if the registering wallet is a compatible Sui standard wallet
    if (registeredWallet.name.toLowerCase().includes('sui') || registeredWallet.name.toLowerCase().includes('slush') || registeredWallet.name.toLowerCase().includes('surf')) {
        selectedWalletInstance = registeredWallet;
        console.log(`Successfully intercepted wallet extension: ${selectedWalletInstance.name}`);
        
        // Change the status text to let the user know an extension was found
        const walletStatus = document.getElementById('wallet-status');
        if (walletStatus && walletStatus.innerText.includes('Disconnected')) {
            walletStatus.innerText = `Status: Found ${selectedWalletInstance.name} (Ready)`;
            walletStatus.style.color = '#3498db';
        }
    }
});

document.addEventListener('DOMContentLoaded', () => {
    const connectBtn = document.getElementById('connect-wallet-btn');
    const walletStatus = document.getElementById('wallet-status');
    const recipientInput = document.getElementById('recipient_address');

    if (!connectBtn) return;

    connectBtn.addEventListener('click', async (e) => {
        e.preventDefault();

        // 2. Fallback: If the event hasn't fired yet, try scanning the standard features list
        if (!selectedWalletInstance && window.suiWallet) {
            selectedWalletInstance = window.suiWallet;
        }

        if (!selectedWalletInstance) {
            alert('No active Sui Extension found! Open your Sui Wallet extension settings and make sure it is turned on, then refresh this page.');
            return;
        }

        try {
            connectBtn.innerText = 'Connecting...';

            // 3. Trigger the standard handshake connection feature 
            const connectFeature = selectedWalletInstance.features['standard:connect'];
            if (!connectFeature) {
                throw new Error("Wallet does not implement standard connection protocols.");
            }

            // Fire the connection pop-up window!
            await connectFeature.connect();
            
            // 4. Retrieve authorized accounts
            const accounts = selectedWalletInstance.accounts;
            
            if (accounts && accounts.length > 0) {
                const userAddress = accounts[0].address;
                
                // Update UI Elements
                connectBtn.innerText = 'Connected ✅';
                connectBtn.style.backgroundColor = '#27ae60';
                
                if (walletStatus) {
                    walletStatus.innerHTML = `Connected via <strong>${selectedWalletInstance.name}</strong>: <code>${userAddress}</code>`;
                    walletStatus.style.color = '#27ae60';
                }
                
                if (recipientInput) {
                    recipientInput.value = userAddress;
                }
            }
        } catch (error) {
            console.error('Connection handshake failed:', error);
            connectBtn.innerText = 'Connect Sui Wallet';
            alert('Connection refused or timed out.');
        }
    });
});
