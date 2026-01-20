import React, { useEffect, useRef } from 'react';
import { Public } from '@mui/icons-material';

const RelationshipGraph = ({ graphData }) => {
    const canvasRef = useRef(null);

    useEffect(() => {
        if (!graphData || !graphData.nodes || !canvasRef.current) return;

        const canvas = canvasRef.current;
        const ctx = canvas.getContext('2d');
        const width = canvas.width;
        const height = canvas.height;

        // Clear canvas
        ctx.clearRect(0, 0, width, height);

        // Simple force-directed layout
        const nodes = graphData.nodes.map((node, i) => ({
            ...node,
            x: width / 2 + Math.cos(i * 2 * Math.PI / graphData.nodes.length) * 150,
            y: height / 2 + Math.sin(i * 2 * Math.PI / graphData.nodes.length) * 150,
            radius: 30
        }));

        // Draw edges
        ctx.strokeStyle = 'rgba(99, 102, 241, 0.3)';
        ctx.lineWidth = 2;

        graphData.edges.forEach(edge => {
            const source = nodes.find(n => n.id === edge.source);
            const target = nodes.find(n => n.id === edge.target);

            if (source && target) {
                ctx.beginPath();
                ctx.moveTo(source.x, source.y);
                ctx.lineTo(target.x, target.y);
                ctx.stroke();

                // Draw relationship label
                const midX = (source.x + target.x) / 2;
                const midY = (source.y + target.y) / 2;
                ctx.fillStyle = '#9CA3AF';
                ctx.font = '10px sans-serif';
                ctx.fillText(edge.relationship, midX, midY);
            }
        });

        // Draw nodes
        nodes.forEach(node => {
            // Node circle
            const color = getNodeColor(node.type);
            ctx.fillStyle = color;
            ctx.beginPath();
            ctx.arc(node.x, node.y, node.radius, 0, 2 * Math.PI);
            ctx.fill();
            ctx.strokeStyle = 'rgba(255,255,255,0.3)';
            ctx.lineWidth = 2;
            ctx.stroke();

            // Node label
            ctx.fillStyle = 'white';
            ctx.font = 'bold 11px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(node.label.substring(0, 15), node.x, node.y + node.radius + 15);

            // Node type
            ctx.font = '9px sans-serif';
            ctx.fillStyle = '#9CA3AF';
            ctx.fillText(node.type, node.x, node.y + node.radius + 28);
        });

    }, [graphData]);

    const getNodeColor = (type) => {
        switch (type) {
            case 'content': return '#8B5CF6';
            case 'domain': return '#3B82F6';
            case 'ip': return '#10B981';
            case 'account': return '#F59E0B';
            case 'platform': return '#EF4444';
            case 'organization': return '#6366F1';
            case 'server': return '#14B8A6';
            default: return '#6B7280';
        }
    };



    if (!graphData || !graphData.nodes || graphData.nodes.length === 0) {
        return (
            <div style={{ padding: '2rem', textAlign: 'center', background: 'rgba(255,255,255,0.05)', borderRadius: '12px' }}>
                <Public style={{ fontSize: '3rem', opacity: 0.3, marginBottom: '1rem' }} />
                <p style={{ color: '#9CA3AF', margin: 0 }}>No relationship data available</p>
            </div>
        );
    }

    return (
        <div>
            <canvas
                ref={canvasRef}
                width={800}
                height={500}
                style={{
                    width: '100%',
                    height: 'auto',
                    background: 'rgba(0,0,0,0.2)',
                    borderRadius: '12px'
                }}
            />

            {/* Legend */}
            <div style={{ marginTop: '1rem', display: 'flex', flexWrap: 'wrap', gap: '1rem', justifyContent: 'center' }}>
                {['content', 'domain', 'ip', 'account', 'platform', 'organization'].map(type => (
                    <div key={type} style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                        <div style={{
                            width: '12px',
                            height: '12px',
                            borderRadius: '50%',
                            background: getNodeColor(type)
                        }} />
                        <span style={{ fontSize: '0.75rem', color: '#9CA3AF', textTransform: 'capitalize' }}>
                            {type}
                        </span>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default RelationshipGraph;
