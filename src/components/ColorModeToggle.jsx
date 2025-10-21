import React from 'react';
import { IconButton, useColorMode, useColorModeValue, Tooltip } from '@chakra-ui/react';
import { FaMoon, FaSun } from 'react-icons/fa';

const ColorModeToggle = () => {
  const { colorMode, toggleColorMode } = useColorMode();
  const SwitchIcon = useColorModeValue(FaMoon, FaSun);
  const tooltipLabel = useColorModeValue('Modo oscuro', 'Modo claro');

  return (
    <Tooltip label={tooltipLabel} placement="bottom">
      <IconButton
        aria-label="Cambiar tema"
        icon={<SwitchIcon />}
        onClick={toggleColorMode}
        variant="ghost"
        color={useColorModeValue('gray.600', 'gray.300')}
        _hover={{
          bg: useColorModeValue('gray.100', 'gray.700'),
        }}
      />
    </Tooltip>
  );
};

export default ColorModeToggle;
