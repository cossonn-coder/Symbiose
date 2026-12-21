// SYMBIOSE — outil « grelinette » à sa place dans l'atelier, en perspective (sprint INTÉRIEUR ATELIER ③) : cf. recettes/interieur_outil.js.
'use strict';
module.exports = require('./interieur_outil')('grelinette', { nom: 'atelier', places: require('./interieur_atelier').PLACES });
