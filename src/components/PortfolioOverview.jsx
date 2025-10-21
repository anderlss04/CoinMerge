import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Stat,
  StatLabel,
  StatNumber,
  StatHelpText,
  StatArrow,
  Card,
  CardHeader,
  CardBody,
  Heading,
  Text,
  useColorModeValue,
  Spinner,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  Table,
  Thead,
  Tbody,
  Tr,
  Th,
  Td,
  Badge,
  Progress
} from '@chakra-ui/react';
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid
} from 'recharts';
import Cookies from 'js-cookie';
import { useNavigate } from 'react-router-dom';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8', '#82ca9d', '#ffc658', '#ff7c7c'];

const PortfolioOverview = () => {
  const [portfolioData, setPortfolioData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const bgColor = useColorModeValue('white', 'gray.800');
  const borderColor = useColorModeValue('gray.200', 'gray.700');
  const textColor = useColorModeValue('gray.800', 'white');

  useEffect(() => {
    fetchPortfolioData();
    // Actualizar cada 30 segundos
    const interval = setInterval(fetchPortfolioData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchPortfolioData = async () => {
    const token = Cookies.get('token');
    if (!token) {
      navigate('/login');
      return;
    }

    try {
      const response = await fetch('http://127.0.0.1:5000/portfolio', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setPortfolioData(data);
        setError(null);
      } else if (response.status === 401) {
        navigate('/login');
      } else {
        setError('Error al cargar datos del portfolio');
      }
    } catch (err) {
      setError('Error de conexión con el servidor');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('es-ES', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);
  };

  const formatNumber = (value, decimals = 8) => {
    return parseFloat(value).toFixed(decimals);
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minH="400px">
        <Spinner size="xl" color="green.500" thickness="4px" />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert status="error" borderRadius="md">
        <AlertIcon />
        <AlertTitle>Error!</AlertTitle>
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    );
  }

  if (!portfolioData || portfolioData.total_value_usd === 0) {
    return (
      <Alert status="info" borderRadius="md">
        <AlertIcon />
        <AlertTitle>Portfolio Vacío</AlertTitle>
        <AlertDescription>
          No se encontraron activos en tu portfolio. Conecta tus exchanges para comenzar.
        </AlertDescription>
      </Alert>
    );
  }

  // Preparar datos para el gráfico de pie (distribución por activo)
  const assetChartData = Object.entries(portfolioData.assets || {})
    .filter(([_, data]) => data.usd_value > 0)
    .map(([currency, data]) => ({
      name: currency,
      value: data.usd_value,
      percentage: data.percentage,
    }))
    .sort((a, b) => b.value - a.value);

  // Preparar datos para el gráfico de exchanges
  const exchangeChartData = Object.entries(portfolioData.exchange_breakdown || {})
    .map(([exchange, data]) => ({
      name: exchange.charAt(0).toUpperCase() + exchange.slice(1),
      value: data.usd_value,
      percentage: data.percentage,
    }))
    .sort((a, b) => b.value - a.value);

  return (
    <Box p={6}>
      <Heading size="lg" mb={6} color={textColor}>
        Portfolio Overview
      </Heading>

      {/* Estadísticas principales */}
      <Grid templateColumns={{ base: '1fr', md: 'repeat(3, 1fr)' }} gap={6} mb={6}>
        <Card bg={bgColor} borderColor={borderColor} borderWidth="1px">
          <CardBody>
            <Stat>
              <StatLabel>Valor Total</StatLabel>
              <StatNumber fontSize="3xl" color="green.500">
                {formatCurrency(portfolioData.total_value_usd)}
              </StatNumber>
              <StatHelpText>
                {portfolioData.total_assets} activos
              </StatHelpText>
            </Stat>
          </CardBody>
        </Card>

        <Card bg={bgColor} borderColor={borderColor} borderWidth="1px">
          <CardBody>
            <Stat>
              <StatLabel>Exchanges Conectados</StatLabel>
              <StatNumber fontSize="3xl">
                {portfolioData.connected_exchanges}
              </StatNumber>
              <StatHelpText>exchanges activos</StatHelpText>
            </Stat>
          </CardBody>
        </Card>

        <Card bg={bgColor} borderColor={borderColor} borderWidth="1px">
          <CardBody>
            <Stat>
              <StatLabel>Activo Principal</StatLabel>
              <StatNumber fontSize="2xl">
                {portfolioData.top_assets && portfolioData.top_assets[0]
                  ? portfolioData.top_assets[0].currency
                  : 'N/A'}
              </StatNumber>
              <StatHelpText>
                {portfolioData.top_assets && portfolioData.top_assets[0]
                  ? `${portfolioData.top_assets[0].percentage.toFixed(2)}% del portfolio`
                  : ''}
              </StatHelpText>
            </Stat>
          </CardBody>
        </Card>
      </Grid>

      {/* Gráficos */}
      <Grid templateColumns={{ base: '1fr', lg: 'repeat(2, 1fr)' }} gap={6} mb={6}>
        {/* Distribución por Activos */}
        <Card bg={bgColor} borderColor={borderColor} borderWidth="1px">
          <CardHeader>
            <Heading size="md">Distribución por Activos</Heading>
          </CardHeader>
          <CardBody>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={assetChartData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percentage }) => `${name}: ${percentage.toFixed(1)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {assetChartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => formatCurrency(value)} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </CardBody>
        </Card>

        {/* Distribución por Exchange */}
        <Card bg={bgColor} borderColor={borderColor} borderWidth="1px">
          <CardHeader>
            <Heading size="md">Distribución por Exchange</Heading>
          </CardHeader>
          <CardBody>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={exchangeChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip formatter={(value) => formatCurrency(value)} />
                <Legend />
                <Bar dataKey="value" fill="#00C49F" />
              </BarChart>
            </ResponsiveContainer>
          </CardBody>
        </Card>
      </Grid>

      {/* Top 5 Activos */}
      <Card bg={bgColor} borderColor={borderColor} borderWidth="1px" mb={6}>
        <CardHeader>
          <Heading size="md">Top 5 Activos</Heading>
        </CardHeader>
        <CardBody>
          <Table variant="simple">
            <Thead>
              <Tr>
                <Th>Activo</Th>
                <Th isNumeric>Cantidad</Th>
                <Th isNumeric>Precio</Th>
                <Th isNumeric>Valor USD</Th>
                <Th>Distribución</Th>
              </Tr>
            </Thead>
            <Tbody>
              {portfolioData.top_assets &&
                portfolioData.top_assets.slice(0, 5).map((asset, index) => (
                  <Tr key={index}>
                    <Td>
                      <Badge colorScheme="green" fontSize="md">
                        {asset.currency}
                      </Badge>
                    </Td>
                    <Td isNumeric>{formatNumber(asset.amount, 4)}</Td>
                    <Td isNumeric>{formatCurrency(asset.price)}</Td>
                    <Td isNumeric fontWeight="bold">
                      {formatCurrency(asset.usd_value)}
                    </Td>
                    <Td>
                      <Box>
                        <Text fontSize="sm" mb={1}>
                          {asset.percentage.toFixed(2)}%
                        </Text>
                        <Progress
                          value={asset.percentage}
                          colorScheme="green"
                          size="sm"
                          borderRadius="md"
                        />
                      </Box>
                    </Td>
                  </Tr>
                ))}
            </Tbody>
          </Table>
        </CardBody>
      </Card>

      {/* Todos los activos */}
      <Card bg={bgColor} borderColor={borderColor} borderWidth="1px">
        <CardHeader>
          <Heading size="md">Todos los Activos</Heading>
        </CardHeader>
        <CardBody>
          <Table variant="simple" size="sm">
            <Thead>
              <Tr>
                <Th>Activo</Th>
                <Th isNumeric>Cantidad</Th>
                <Th isNumeric>Precio USD</Th>
                <Th isNumeric>Valor Total USD</Th>
                <Th isNumeric>% Portfolio</Th>
              </Tr>
            </Thead>
            <Tbody>
              {Object.entries(portfolioData.assets || {})
                .filter(([_, data]) => data.amount > 0)
                .sort(([_, a], [__, b]) => b.usd_value - a.usd_value)
                .map(([currency, data], index) => (
                  <Tr key={index}>
                    <Td>
                      <Badge colorScheme="blue">{currency}</Badge>
                    </Td>
                    <Td isNumeric>{formatNumber(data.amount, 6)}</Td>
                    <Td isNumeric>{formatCurrency(data.price)}</Td>
                    <Td isNumeric fontWeight="semibold">
                      {formatCurrency(data.usd_value)}
                    </Td>
                    <Td isNumeric>{data.percentage.toFixed(2)}%</Td>
                  </Tr>
                ))}
            </Tbody>
          </Table>
        </CardBody>
      </Card>

      <Text fontSize="xs" color="gray.500" mt={4} textAlign="center">
        Última actualización: {new Date(portfolioData.timestamp).toLocaleString('es-ES')}
      </Text>
    </Box>
  );
};

export default PortfolioOverview;
