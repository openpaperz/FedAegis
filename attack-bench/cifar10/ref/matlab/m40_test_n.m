x = 10:10:200;
my =  [66.88,74.98,78.03,79.75,81.39,82.28,82.80,83.57,83.97,84.42,84.79,85.10,85.35,85.60,85.75,85.95,86.08,86.27,86.46,86.54];
my = my/100;
krum = [0.6096 0.6771 0.7283 0.7505 0.7554 0.7609 0.7753 0.7893 0.7909 0.7994        0.8145 0.8097 0.8149 0.8242 0.827 0.8303 0.8278 0.8333 0.8357 0.8396];
user = [0.5617 0.7123 0.7443 0.7741 0.7909 0.7934 0.809 0.8188 0.824 0.8293        0.8426 0.8382 0.8454 0.8444 0.8469 0.8499 0.845 0.8489 0.8524 0.8538];
avg = [0.6235 0.7214 0.7547 0.7817 0.7878 0.803 0.8118 0.8206 0.8236 0.8314       0.8408 0.8379 0.841 0.8444 0.8471 0.8496 0.8515 0.8545 0.8585 0.8596];

mc = [62, 107, 7] / 255;
kc = [237, 177, 32] / 255;
uc = [126, 47, 142] / 255;
ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'BIT-FL');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.7, 0.875]); % Set the axis limits.
yticks(0.7:0.05:0.85); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
%exportgraphics(gcf, './image/40_nonatt_test_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
