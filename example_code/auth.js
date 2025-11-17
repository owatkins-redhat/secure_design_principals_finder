// Example JavaScript authentication code with vulnerabilities

const express = require('express');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcrypt');

// VULNERABILITY: Hardcoded secret key
const JWT_SECRET = 'my-secret-key';

// VULNERABILITY: Weak password requirements
function validatePassword(password) {
    // Only checking length, no complexity requirements
    return password.length >= 6;
}

// VULNERABILITY: Insufficient salt rounds for bcrypt
async function hashPassword(password) {
    // Using only 5 rounds (should be at least 10-12)
    return await bcrypt.hash(password, 5);
}

// VULNERABILITY: No rate limiting on login
async function login(req, res) {
    const { username, password } = req.body;
    
    // VULNERABILITY: SQL query concatenation (if using SQL)
    const query = `SELECT * FROM users WHERE username = '${username}'`;
    
    try {
        // Simulated user fetch
        const user = await fetchUser(username);
        
        // VULNERABILITY: Timing attack possible
        if (!user) {
            return res.status(401).json({ error: 'Invalid credentials' });
        }
        
        const validPassword = await bcrypt.compare(password, user.passwordHash);
        
        if (!validPassword) {
            // VULNERABILITY: Different response timing reveals user existence
            return res.status(401).json({ error: 'Invalid credentials' });
        }
        
        // VULNERABILITY: Token with no expiration
        const token = jwt.sign(
            { userId: user.id, username: user.username },
            JWT_SECRET
            // Missing expiration: { expiresIn: '1h' }
        );
        
        // VULNERABILITY: Sending sensitive data in response
        res.json({
            token: token,
            user: {
                id: user.id,
                username: user.username,
                email: user.email,
                // VULNERABILITY: Exposing internal data
                passwordHash: user.passwordHash,
                secretKey: user.apiKey
            }
        });
        
    } catch (error) {
        // VULNERABILITY: Leaking error details to client
        res.status(500).json({ 
            error: error.message,
            stack: error.stack
        });
    }
}

// VULNERABILITY: Weak token validation
function authenticateToken(req, res, next) {
    const token = req.headers['authorization'];
    
    // VULNERABILITY: Not checking if token exists
    // VULNERABILITY: No Bearer prefix validation
    jwt.verify(token, JWT_SECRET, (err, user) => {
        if (err) {
            // VULNERABILITY: Generic error message doesn't help legitimate users
            return res.sendStatus(403);
        }
        req.user = user;
        next();
    });
}

// VULNERABILITY: Insecure password reset
async function resetPassword(req, res) {
    const { email, newPassword } = req.body;
    
    // VULNERABILITY: No token validation for password reset
    // VULNERABILITY: No rate limiting
    // VULNERABILITY: No notification to user
    
    const hashedPassword = await hashPassword(newPassword);
    
    // VULNERABILITY: Direct password update without verification
    await updateUserPassword(email, hashedPassword);
    
    res.json({ message: 'Password reset successfully' });
}

// VULNERABILITY: Storing tokens in localStorage (XSS vulnerable)
function storeToken(token) {
    localStorage.setItem('authToken', token);
    // Should use httpOnly cookies instead
}

// VULNERABILITY: No CSRF protection
app.post('/api/transfer', authenticateToken, async (req, res) => {
    const { amount, toAccount } = req.body;
    // No CSRF token validation
    await transferMoney(req.user.id, toAccount, amount);
    res.json({ success: true });
});

module.exports = {
    login,
    authenticateToken,
    resetPassword,
    hashPassword,
    validatePassword
};

