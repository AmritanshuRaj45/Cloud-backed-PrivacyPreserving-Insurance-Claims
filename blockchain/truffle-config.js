const HDWalletProvider = require('@truffle/hdwallet-provider');

// Use one private key from your Ganache instance
const privateKey = '0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d';
const rpcUrl = 'http://13.61.1.131:8545';   // your EC2 public IP with Ganache RPC

module.exports = {
  networks: {
    // Local Ganache (for quick local testing)
    development: {
      host: "127.0.0.1",
      port: 8545,
      network_id: "*",
    },

    // Cloud-hosted blockchain node (EC2 Ganache)
    cloud: {
      provider: () => new HDWalletProvider(privateKey, rpcUrl),
      network_id: "*",
      gas: 3000000,
      gasPrice: 2000000000,
      timeoutBlocks: 200,
      networkCheckTimeout: 100000,
      skipDryRun: true,
    },
  },

  compilers: {
    solc: {
      version: "0.8.21",
    },
  },
};
