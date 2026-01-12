import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Container, Paper, TextField, Button, Typography, Alert, Box } from '@mui/material';
import axios from 'axios';
// import { useNavigate } from 'react-router-dom';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const LoginPage: React.FC = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const { login } = useAuth();
    // const navigate = useNavigate ? useNavigate() : (() => () => { }); // Removed unused variable

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');

        // FastAPI requires form-urlencoded for OAuth2PasswordRequestForm
        const params = new URLSearchParams();
        params.append('username', email);
        params.append('password', password);

        try {
            const response = await axios.post(`${API_URL}/auth/login`, params, {
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
            });
            // Success
            login(response.data.access_token, email);
            // Force reload to clear any stale state and ensure auth headers are picked up
            window.location.href = "/";
        } catch (err) {
            setError('Invalid credentials');
        }
    };

    return (
        <Container maxWidth="xs">
            <Box sx={{ mt: 8, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <Paper elevation={3} sx={{ p: 4, width: '100%' }}>
                    <Typography component="h1" variant="h5" align="center" gutterBottom>
                        Advisor Login
                    </Typography>
                    <Typography variant="body2" color="textSecondary" align="center" sx={{ mb: 2 }}>
                        (Default: admin@csueb.edu / admin123)
                    </Typography>

                    {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

                    <form onSubmit={handleSubmit}>
                        <TextField
                            margin="normal"
                            required
                            fullWidth
                            id="email"
                            label="Email Address"
                            name="email"
                            autoComplete="email"
                            autoFocus
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                        />
                        <TextField
                            margin="normal"
                            required
                            fullWidth
                            name="password"
                            label="Password"
                            type="password"
                            id="password"
                            autoComplete="current-password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                        />
                        <Button
                            type="submit"
                            fullWidth
                            variant="contained"
                            color="primary"
                            sx={{ mt: 3, mb: 2 }}
                        >
                            Sign In
                        </Button>
                    </form>
                </Paper>
            </Box>
        </Container>
    );
};
