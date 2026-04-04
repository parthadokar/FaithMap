export const RELIGIONS = {
  Christianity: {
    color: '#F5F5F0',
    borderColor: '#C8C8C0',
    hatchColor: '#E0E0D8',
    label: 'Christianity'
  },
  Islam: {
    color: '#2D7D46',
    borderColor: '#1A5C30',
    hatchColor: '#3D9D56',
    label: 'Islam'
  },
  Hinduism: {
    color: '#E8780A',
    borderColor: '#C05E00',
    hatchColor: '#F09030',
    label: 'Hinduism'
  },
  Buddhism: {
    color: '#C8960C',
    borderColor: '#A07000',
    hatchColor: '#E0B030',
    label: 'Buddhism'
  },
  Judaism: {
    color: '#2954A3',
    borderColor: '#1A3A80',
    hatchColor: '#4070C0',
    label: 'Judaism'
  },
  Folk: {
    color: '#A0522D',
    borderColor: '#7A3A1A',
    hatchColor: '#C07040',
    label: 'Folk / Traditional'
  },
  Sikhism: {
    color: '#1A7A6E',
    borderColor: '#0F5A50',
    hatchColor: '#2A9A8E',
    label: 'Sikhism'
  },
  Other: {
    color: '#7B5EA7',
    borderColor: '#5A3A80',
    hatchColor: '#9B7EC7',
    label: 'Other Religions'
  },
  Unaffiliated: {
    color: '#9E9E9E',
    borderColor: '#707070',
    hatchColor: '#BEBEBE',
    label: 'Unaffiliated / None'
  },
  Neutral: {
    color: '#E0DDD8',
    borderColor: '#B0ADA8',
    hatchColor: '#E0DDD8',
    label: 'No Data'
  }
};

export const RELIGION_ORDER = [
  'Christianity', 'Islam', 'Hinduism', 'Buddhism',
  'Judaism', 'Folk', 'Sikhism', 'Other', 'Unaffiliated'
];

export function formatPop(n) {
  if (!n || n === 0) return '0';
  if (n >= 1e9) return (n / 1e9).toFixed(2) + 'B';
  if (n >= 1e6) return Math.round(n / 1e6) + 'M';
  if (n >= 1e3) return Math.round(n / 1e3) + 'K';
  return String(n);
}
