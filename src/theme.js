import { extendTheme } from '@chakra-ui/react';

// Configuración del tema personalizado de CoinMerge
const theme = extendTheme({
  config: {
    initialColorMode: 'light',
    useSystemColorMode: true,
  },
  colors: {
    brand: {
      50: '#e6f7ed',
      100: '#c2ebd5',
      200: '#9adfbb',
      300: '#70d3a0',
      400: '#4ac78b',
      500: '#16ba76',
      600: '#0fa865',
      700: '#089152',
      800: '#04793f',
      900: '#005d29',
    },
    green: {
      50: '#e6f7ed',
      100: '#c2ebd5',
      200: '#9adfbb',
      300: '#70d3a0',
      400: '#4ac78b',
      500: '#16ba76',
      600: '#0fa865',
      700: '#089152',
      800: '#04793f',
      900: '#005d29',
    },
  },
  fonts: {
    heading: `-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif`,
    body: `-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif`,
  },
  styles: {
    global: (props) => ({
      body: {
        bg: props.colorMode === 'dark' ? 'gray.900' : 'gray.50',
        color: props.colorMode === 'dark' ? 'white' : 'gray.800',
      },
    }),
  },
  components: {
    Button: {
      defaultProps: {
        colorScheme: 'green',
      },
      variants: {
        solid: (props) => ({
          bg: props.colorMode === 'dark' ? 'green.500' : 'green.600',
          color: 'white',
          _hover: {
            bg: props.colorMode === 'dark' ? 'green.600' : 'green.700',
          },
        }),
      },
    },
    Card: {
      baseStyle: (props) => ({
        container: {
          bg: props.colorMode === 'dark' ? 'gray.800' : 'white',
          borderColor: props.colorMode === 'dark' ? 'gray.700' : 'gray.200',
          boxShadow: props.colorMode === 'dark' ? 'dark-lg' : 'md',
        },
      }),
    },
  },
});

export default theme;
