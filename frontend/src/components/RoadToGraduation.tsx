import React, { useEffect, useState } from 'react';
import { Box, Typography, LinearProgress, Paper } from '@mui/material';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

interface ProgressData {
    student_id: string;
    program: string;
    total_required: number;
    total_earned: number;
    transfer_credits: number;
    enrolled_credits: number;
    progress_percentage: number;
    remaining_credits: number;
}

interface Props {
    studentId: string;
}

const RoadToGraduation: React.FC<Props> = ({ studentId }) => {
    const { token } = useAuth();
    const [data, setData] = useState<ProgressData | null>(null);

    useEffect(() => {
        const fetchProgress = async () => {
            try {
                const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
                const response = await axios.get(`${API_URL}/students/${studentId}/progress`, {
                    headers: { Authorization: `Bearer ${token}` }
                });
                setData(response.data);
            } catch (error) {
                console.error("Failed to fetch progress", error);
            }
        };

        if (token && studentId) {
            fetchProgress();
        }
    }, [studentId, token]);

    if (!data) return null;

    return (
        <Paper elevation={3} sx={{ p: 2, mt: 2, mb: 2 }}>
            <Typography variant="h6" gutterBottom>
                Road to Graduation: {data.program}
            </Typography>

            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <Box sx={{ width: '100%', mr: 1 }}>
                    {/* CSUEB Red Progress Bar */}
                    <LinearProgress
                        variant="determinate"
                        value={data.progress_percentage}
                        sx={{
                            height: 12,
                            borderRadius: 6,
                            backgroundColor: '#e5e7eb', // gray-200
                            '& .MuiLinearProgress-bar': {
                                backgroundColor: '#C8102E' // CSUEB Red
                            }
                        }}
                    />
                </Box>
                <Box sx={{ minWidth: 35 }}>
                    <Typography variant="body2" color="text.secondary">{`${Math.round(data.progress_percentage)}%`}</Typography>
                </Box>
            </Box>

            <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1 }}>
                <Typography variant="body2">
                    <strong>Earned:</strong> {data.total_earned} Credits
                    (Transfer: {data.transfer_credits}, CSUEB: {data.enrolled_credits})
                </Typography>
                <Typography variant="body2" color="error">
                    <strong>Remaining:</strong> {data.remaining_credits} Credits
                </Typography>
            </Box>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                Goal: {data.total_required} Credits Required
            </Typography>
        </Paper>
    );
};

export default RoadToGraduation;
