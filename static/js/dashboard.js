async function loadDashboard() {
    try {
        const response = await fetch('/api/dashboard/stats');
        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        const { invoices, payments, channels } = data;

        const totalBalance = channels.reduce((sum, ch) => sum + ch.local_balance_sats, 0);
        const totalCapacity = channels.reduce((sum, ch) => sum + ch.capacity_sats, 0);
        const totalReceived = invoices.filter(i => i.status === 'paid').reduce((sum, i) => sum + i.amount_msats / 1000, 0);
        const totalSent = payments.filter(p => p.status === 'succeeded').reduce((sum, p) => sum + p.amount_msats / 1000, 0);

        document.getElementById('balance').textContent = formatSats(totalBalance) + ' sats';
        document.getElementById('channels-count').textContent = `${channels.length} active ${channels.length === 1 ? 'channel' : 'channels'}`;

        document.getElementById('capacity').textContent = formatSats(totalCapacity) + ' sats';
        const percentage = totalBalance > 0 ? ((totalBalance / totalCapacity) * 100).toFixed(1) : 0;
        document.getElementById('capacity-percentage').textContent = `${percentage}% available`;

        document.getElementById('received').textContent = formatSats(totalReceived) + ' sats';
        const paidInvoicesCount = invoices.filter(i => i.status === 'paid').length;
        document.getElementById('paid-invoices').textContent = `${paidInvoicesCount} paid invoices`;

        document.getElementById('sent').textContent = formatSats(totalSent) + ' sats';
        const completedPaymentsCount = payments.filter(p => p.status === 'succeeded').length;
        document.getElementById('completed-payments').textContent = `${completedPaymentsCount} completed payments`;

        renderInvoices(invoices);
        renderPayments(payments);

        document.getElementById('loading').classList.add('hidden');
        document.getElementById('dashboard-content').classList.remove('hidden');
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showError('Failed to load dashboard data');
    }
}

function renderInvoices(invoices) {
    const container = document.getElementById('invoices-list');

    if (invoices.length === 0) {
        container.innerHTML = '<p class="text-sm text-gray-500 text-center py-8">No invoices yet</p>';
        return;
    }

    container.innerHTML = invoices.slice(0, 5).map(invoice => `
        <div class="flex items-center justify-between py-3 border-b border-gray-100">
            <div class="flex-1">
                <p class="text-sm font-medium text-gray-900">${invoice.description || 'No description'}</p>
                <p class="text-xs text-gray-500">${formatDate(invoice.created_at)}</p>
            </div>
            <div class="text-right">
                <p class="text-sm font-semibold text-gray-900">+${formatSats(invoice.amount_msats / 1000)} sats</p>
                <span class="text-xs px-2 py-1 rounded-full ${
                    invoice.status === 'paid' ? 'bg-green-100 text-green-700' :
                    invoice.status === 'pending' ? 'bg-yellow-100 text-yellow-700' :
                    'bg-gray-100 text-gray-700'
                }">${invoice.status}</span>
            </div>
        </div>
    `).join('');
}

function renderPayments(payments) {
    const container = document.getElementById('payments-list');

    if (payments.length === 0) {
        container.innerHTML = '<p class="text-sm text-gray-500 text-center py-8">No payments yet</p>';
        return;
    }

    container.innerHTML = payments.slice(0, 5).map(payment => `
        <div class="flex items-center justify-between py-3 border-b border-gray-100">
            <div class="flex-1">
                <p class="text-sm font-medium text-gray-900">${payment.destination.substring(0, 20)}...</p>
                <p class="text-xs text-gray-500">${formatDate(payment.created_at)}</p>
            </div>
            <div class="text-right">
                <p class="text-sm font-semibold text-gray-900">-${formatSats(payment.amount_msats / 1000)} sats</p>
                <span class="text-xs px-2 py-1 rounded-full ${
                    payment.status === 'succeeded' ? 'bg-green-100 text-green-700' :
                    payment.status === 'pending' ? 'bg-yellow-100 text-yellow-700' :
                    'bg-red-100 text-red-700'
                }">${payment.status}</span>
            </div>
        </div>
    `).join('');
}

if (document.getElementById('dashboard-content')) {
    loadDashboard();
}
