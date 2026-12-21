// SYMBIOSE — outil « coupe_branches » à sa place dans l'abri, en perspective (sprint PERSPECTIVE DES INTÉRIEURS ②) : cf. recettes/interieur_outil.js.
'use strict';
module.exports = require('./interieur_outil')('coupe_branches', { nom: 'abri', places: require('./interieur_abri').PLACES });
